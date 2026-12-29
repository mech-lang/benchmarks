"""Pair Mech CPU timings with the pinned sequential Futhark C implementations."""
import argparse
import json
import math
import platform
import statistics
import struct
import subprocess
import tempfile
from datetime import datetime, timezone
from itertools import chain
from pathlib import Path

from cases import Case, hull_case, matrix, mg_case
from qualify import POINTS, generate_points, point_generator
from run import file_digest, measure
from upstream import PROGRAMS, compile_reference, evaluate, study_nbody


def timed(exe, entry, samples, *args):
    path = exe.with_suffix(".times")
    output = evaluate(exe, entry, *args, options=["-r", str(samples), "-t", path])
    times = [int(line) / 1e6 for line in path.read_text().splitlines()]
    if len(times) != samples or any(t <= 0 for t in times):
        raise ValueError(f"invalid times for {entry}")
    return output, times


def mg(exe, samples, n=16, steps=4):
    case = mg_case(n, steps, None)
    flat = case.inputs["B"]["values"]
    lines = [flat[i:i+n] for i in range(0, n**3, n)]
    cube = [lines[i:i+n] for i in range(0, n**2, n)]
    result, times = timed(exe, "mgSAC", samples, steps, cube)
    case.expected = [result]
    return case, times


def attention(exe, samples, n=1024, d=64):
    # Binary fractions ensure both input readers receive identical FP32 values.
    # The archived main64 requires multiples of 1024. Keep its chunk unchanged.
    def pattern(a, b):
        return [[((a*i + b*j + i*j) % 31 - 15) / 64.0 for j in range(d)] for i in range(n)]
    q, k, v = pattern(3, 7), pattern(11, 17), pattern(5, 19)
    result, times = timed(exe, "main64", samples, [q[i:i+d] for i in range(0, n, d)], k, v)
    data = dict(Q=matrix(q), K=matrix(k), V=matrix(v), count={"u64": n})
    return Case("attention", f"{n}-{d}", data,
                [x for block in result for row in block for x in row]), times


def hull(exe, samples, generator, dataset, n=1024):
    path = generator.with_suffix(".dat")
    generate_points(generator, dataset, n, path)
    ps = [[float(x), float(y)] for x, y in struct.iter_unpack("<II", path.read_bytes())]
    lookup = {tuple(p): i + 1 for i, p in enumerate(ps)}
    if len(lookup) != n:
        raise ValueError("ambiguous duplicate coordinates in control")
    result, times = timed(exe, "main", samples, ps)
    return hull_case(f"{dataset}-{n}", ps, [lookup[tuple(p)] for p in result]), times


def relative_error(samples):
    return statistics.stdev(samples) / math.sqrt(len(samples)) / statistics.mean(samples)


def score(row, times):
    if row["status"] == "passed":
        if len(times) != len(row["samples_seconds"]) or len(times) < 2 or any(
                t <= 0 or not math.isfinite(t) for t in times):
            raise ValueError("missing or invalid reference timings")
        row["futhark_c_samples_seconds"] = times
        row["futhark_c_mean_seconds"] = statistics.mean(times)
        row["futhark_c_relative_standard_error"] = relative_error(times)
        row["futhark_relative_to_mech"] = row["mean_seconds"] / statistics.mean(times)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--driver", type=Path, required=True)
    parser.add_argument("--cfal", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--samples", type=int, default=15)
    parser.add_argument("--timeout", type=int, default=240)
    parser.add_argument("kernels", nargs="*")
    args = parser.parse_args()
    if args.samples < 2:
        parser.error("at least two timed calls required")
    report = dict(started_utc=datetime.now(timezone.utc).isoformat(), system=platform.platform(),
                  driver_sha256=file_digest(args.driver),
                  futhark=subprocess.check_output(["futhark", "--version"], text=True).splitlines()[0],
                  reference="CFAL Futhark C", runs=[])
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        for kernel in args.kernels or PROGRAMS:
            exe = compile_reference(args.cfal, kernel, tmp)
            if kernel == "quickhull":
                generator = point_generator(args.cfal, tmp)
            for dataset in (POINTS if kernel == "quickhull" else [None]):
                if kernel == "nbody":
                    case = study_nbody(exe, 1000, 3)
                elif kernel == "multigrid":
                    case, times = mg(exe, args.samples)
                elif kernel == "attention":
                    case, times = attention(exe, args.samples)
                else:
                    case, times = hull(exe, args.samples, generator, dataset)
                row = measure(args.driver, case, args.samples, False, args.timeout,
                              "attention-f32" if kernel == "attention" else kernel,
                              exe if kernel == "nbody" else None)
                row["futhark_source_sha256"] = PROGRAMS[kernel][1]
                report["runs"].append(score(row, row.get("futhark_c_samples_seconds", [])
                                            if kernel == "nbody" else times))
                print(kernel, case.name, row["status"], row.get("futhark_relative_to_mech", row.get("error")),
                      flush=True)
                args.output.write_text(json.dumps(report, indent=2) + "\n")
    if any(r["status"] != "passed" for r in report["runs"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
