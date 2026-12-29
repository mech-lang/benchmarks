"""Run the 48-line recursive source directly against the study's PBBS control."""
import argparse
import math
import os
from pathlib import Path
from statistics import fmean, stdev
import subprocess
import tempfile

import baseline_cpu as cpu
from draft16_suite import archive, check
from hull_fusion import PBBS, build
from hull_order_check import measure
from multigrid_order_check import vm_counters
from qualify import generate_points
from run import file_digest

SAMPLES = 5
PAIR_LIMIT = 6
PROGRAMS = ("mech", "pbbs")


def rse(values):
    if len(values) < 2:
        return None
    return stdev(values) / math.sqrt(len(values)) / fmean(values)


def times(launches, program):
    return [cpu.checked_time(t) for call in launches if call["program"] == program
            for t in call["seconds"]]


def precise(launches):
    return all(rse(times(launches, program)) < 0.03 for program in PROGRAMS)


def order(index, pair):
    return PROGRAMS if (index + pair) % 2 == 0 else PROGRAMS[::-1]


def collect(args, tmp):
    check(subprocess.check_output(["git", "status", "--porcelain"], cwd=args.mech),
          b"", "compiler worktree")
    data = cpu.metadata(args, 1)
    prior = archive("apple-m1-hull-fusion/paired")
    pbbs = archive(PBBS)
    args.pbbs, args.samples, args.inputs = args.native / "hull", SAMPLES, tmp
    check(file_digest(args.pbbs), pbbs["executable_sha256"], "PBBS executable")
    for key in ("cpu", "system", "power", "workers", "cfal"):
        check(data[key], pbbs[key], key)
    worker = build(args, tmp, data)
    for key in ("source_sha256", "object_sha256", "host_sha256"):
        check(data["build"][key], prior["build"][key], key)
    for key in ("controls", "indexed_scans", "recursive_frames", "stack_bytes"):
        check(data.pop(key), prior[key], key)
    data.update(controls_checked=len(prior["controls"]), native_sha256=file_digest(args.pbbs),
                generator_sha256=file_digest(args.native/"gen_points"),
                page_bytes=os.sysconf("SC_PAGE_SIZE"))
    print("Verified", data["build"]["object_sha256"], data["controls_checked"], "controls")
    for index, ref in enumerate(pbbs["runs"]):
        name = ref["dataset"]
        points = tmp/name/"points.bin"
        points.parent.mkdir()
        generate_points(args.native/"gen_points", name, ref["n"], points)
        check(file_digest(points), ref["input_sha256"], "point cloud")
        launches = []
        data["runs"].append(dict(dataset=name, n=ref["n"], input_sha256=ref["input_sha256"],
                                 count=ref["optimized_count"], launches=launches))
        for pair in range(PAIR_LIMIT):
            for program in order(index, pair):
                with tempfile.TemporaryDirectory(dir=tmp) as path:
                    before = vm_counters()
                    call = measure(args, worker, ref, Path(path), program)
                    after = vm_counters()
                call.update(vm_pages={k: after[k]-before[k] for k in before})
                launches.append(call)
                print(name, program, call["seconds"], flush=True)
                cpu.save(args, data)
            # Stop only after a full block covering both launch orders.
            if (pair + 1) % 2 == 0 and precise(launches):
                break
        points.unlink()


def verify(data):
    """Return validated call times in the study's input order."""
    reference = archive(PBBS)
    prior = archive("apple-m1-hull-fusion/paired")
    for key in ("cpu", "system", "power", "workers", "cfal"):
        check(data[key], reference[key], key)
    check(data["native_sha256"], reference["executable_sha256"], "PBBS executable")
    check(data["controls_checked"], len(prior["controls"]), "small inputs")
    check(data["source"], prior["source"], "Mech source")
    for key in ("source_sha256", "object_sha256", "host_sha256"):
        check(data["build"][key], prior["build"][key], key)
    results = {}
    for i, (row, ref) in enumerate(zip(data["runs"], reference["runs"], strict=True)):
        for key in ("dataset", "n", "input_sha256"):
            check(row[key], ref[key], key)
        check(row["count"], ref["optimized_count"], "vertex count")
        calls = row["launches"]
        if len(calls) not in range(4, PAIR_LIMIT*2+1, 4):
            raise ValueError("incomplete Quickhull launch block")
        for j, call in enumerate(calls):
            check(call["program"], order(i, j//2)[j % 2], "launch order")
            check(call["ordered_sha256"], ref["optimized_sha256"], "ordered PBBS indices")
            check(len(call["seconds"]), SAMPLES, "timed calls per launch")
            if call["program"] == "mech":
                cpu.checked_time(call["warmup"])
            if j and j % 4 == 0 and precise(calls[:j]):
                raise ValueError("extra samples after reaching precision target")
        if len(calls) < PAIR_LIMIT*2 and not precise(calls):
            raise ValueError("stopped before the precision target")
        results[row["dataset"]] = tuple(times(calls, side) for side in PROGRAMS)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("mech", "native", "work"):
        parser.add_argument("--"+key, type=lambda p: Path(p).resolve(), required=True)
    args = parser.parse_args()
    args.kernel = "quickhull"
    args.work.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        collect(args, Path(folder))
