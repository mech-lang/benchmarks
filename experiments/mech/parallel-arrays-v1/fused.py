"""Qualify the original N-body program. Keep separate source and symmetric controls."""
import argparse
import json
import platform
import statistics
import struct
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from array_cpu import nbody
from local import relative_error, score
from run import ROOT, check, digest, file_digest
from upstream import compile_reference, nbody_result, study_nbody


def compile_pair(driver, tmp, profile, schedule="source"):
    records = {}
    objects = []
    if schedule not in ("source", "symmetric"):
        raise ValueError("tile controls require an explicit source or symmetric schedule")
    if schedule == "symmetric":
        names = ["Xb", "Xa", "Yb", "Ya", "Zb", "Za", "Mb", "Ma"]
        inputs = [[name, 24+4*i, *([4, 1] if i % 2 == 0 else [1, 4])]
                  for i, name in enumerate(names)]
        kernel = ("nbody-symmetric-tile", names, inputs, [[4*i, 4] for i in range(6)], 4)
    else:
        kernel = ("nbody-tile", ["P", "M"], [["P", 3, 8, 3], ["Q", 27, 1, 3], ["M", 30, 8, 1]],
                  [[0, 3]], 3)
    for name, stream, inputs, state, length in [
            kernel,
            ("nbody-step", [], [["P", 0, 8, 3], ["V", 24, 8, 3], ["A", 48, 8, 3],
                                ["delta", 72, 1, 1]], [], 48)]:
        src = ROOT / (name + ".mec")
        obj = tmp / (name + ".o")
        meta = json.loads(subprocess.check_output([driver, src, obj, profile, *stream]))
        frame = {"nbody-step": 73, "nbody-tile": 38,
                 "nbody-symmetric-tile": 56}[name]
        if (meta["inputs"] != inputs or meta["states"] != state or meta["len"] != length
                or meta["state"] != [0.0] * frame or meta["stream"] != stream
                or not meta["simd"] or meta["profile"] != profile):
            raise ValueError(f"unexpected native frame for {name}")
        symbols = subprocess.check_output(["nm", "-g", obj], text=True)
        if ("mech_stream" if stream else "mech_observe") not in symbols:
            raise ValueError("missing entry")
        records[name] = dict(source_sha256=file_digest(src), object_sha256=file_digest(obj))
        if platform.system() == "Darwin" and platform.machine() == "arm64":
            asm = subprocess.check_output(["otool", "-tv", obj], text=True)
            records[name]["instructions"] = {op: asm.count(op) for op in
                                              ["fsqrt.2d", "fdiv.2d", "fmla.2d", "fmadd"]}
        if not stream and meta.get("checked"):
            objects.extend(["--cfg", "checked_observer"])
        objects += ["-C", f"link-arg={obj}"]
    if schedule != "source":
        objects.extend(["--cfg", schedule])
    worker = tmp / "fused_worker"
    subprocess.run(["rustc", "--edition=2024", "-C", "opt-level=3", *objects,
                    ROOT / "fused_worker.rs", "-o", worker], check=True)
    return worker, records


def run(worker, case, samples, threads, timeout):
    data = case.inputs
    n = data["count"]["u64"]
    if n % 8 or n < 8 or threads < 1 or threads > n//8:
        raise ValueError("expected complete tiles and 1..N/8 workers")
    raw = struct.pack(f"<{n*4}d", *data["P"]["values"], *data["M"]["values"])
    output = subprocess.check_output([worker, str(data["iterations"]["u64"]), str(data["delta"]),
                                      str(threads), str(samples)], input=raw, timeout=timeout)
    samples = max(1, samples)
    words = struct.unpack(f"<{samples + 3*n}d", output)
    result = dict(status="ok", mode="aot-stream", shape=[n, 3], element="f64",
                  samples_seconds=list(words[:samples]), values=list(words[samples:]))
    return result


def measure(driver, tmp, case, samples, threads, timeout, profile, schedule):
    if schedule == "auto":
        if profile != "strict":
            raise ValueError("the automatic stream uses ordered FP64 arithmetic")
        return nbody(driver, tmp, case, samples, threads, timeout)
    worker, objects = compile_pair(driver, tmp, profile, schedule)
    return (dict(objects=objects, worker_sha256=file_digest(worker)),
            run(worker, case, samples, threads, timeout))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--driver", type=Path, required=True)
    parser.add_argument("--cfal", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--scale", nargs=2, type=int, default=(1000, 3))
    parser.add_argument("--samples", type=int, default=15)
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--threads", type=int, nargs="+", default=[1])
    parser.add_argument("--profile", choices=["strict", "fast"], nargs="+", default=["strict"])
    parser.add_argument("--schedule", choices=["source", "auto", "symmetric"], default="auto")
    args = parser.parse_args()
    if args.schedule == "auto" and "fast" in args.profile:
        parser.error("the automatic stream requires the strict FP64 profile")
    if args.schedule == "symmetric" and args.threads != [1]:
        parser.error("the symmetric traversal updates both endpoints and requires one worker")
    if (args.samples < 2 or min(args.threads) < 1 or args.scale[0] < 1 or args.scale[1] < 0
            or (args.schedule != "auto" and args.scale[0] % 8)):
        parser.error("invalid samples, workers or input geometry")
    report = dict(schedule=args.schedule, started_utc=datetime.now(timezone.utc).isoformat(), system=platform.platform(),
                  reference="CFAL Futhark C", driver_sha256=file_digest(args.driver), runs=[])
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        exe = compile_reference(args.cfal, "nbody", tmp)
        case = study_nbody(exe, *args.scale)
        case.expected, times = nbody_result(exe, case.inputs, args.samples)
        for profile in args.profile:
            for threads in args.threads:
                row = dict(kernel="nbody", case=case.name, profile=profile, threads=threads,
                           input_sha256=digest(json.dumps(case.inputs, sort_keys=True).encode()))
                try:
                    meta, result = measure(args.driver, tmp, case, args.samples, threads,
                                           args.timeout, profile, args.schedule)
                    mode = "array-aot" if args.schedule == "auto" else "aot-stream"
                    row.update(meta, mode=mode)
                    error = check(case, result, args.samples, mode)
                    samples = result["samples_seconds"]
                    row.update(status="passed", max_abs_error=error, cells=len(case.expected),
                               output_sha256=digest(json.dumps(result["values"]).encode()),
                               samples_seconds=samples, mean_seconds=statistics.mean(samples),
                               relative_standard_error=relative_error(samples),
                               median_seconds=statistics.median(samples))
                    if threads == 1:
                        score(row, times)
                except (ValueError, subprocess.SubprocessError) as exc:
                    row.update(status="failed", error=str(exc))
                report["runs"].append(row)
                print(profile, threads, row.get("error", row.get("mean_seconds")),
                      row.get("futhark_relative_to_mech"), flush=True)
                args.output.write_text(json.dumps(report, indent=2) + "\n")
    if any(r["status"] != "passed" for r in report["runs"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
