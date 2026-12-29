"""Time identical compiled FP32 programs on four Apple CPU workers and Metal."""
import argparse
from array import array
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import platform
import subprocess
import sys

from baseline_cpu import checked_time, output, run_c
from draft16_suite import archive, check
from grid_portability import STUDY as GRIDS
from nbody_report import STUDY
from run import ROOT, file_digest

FLAGS = ["-std=c++20", "-O3", "-ffp-contract=off", "-fobjc-arc", "-mcpu=apple-m1"]
TARGETS = ("cpu", "metal")


def now():
    return datetime.now(timezone.utc).isoformat()


def compile_case(mech, work, grid, n, steps):
    driver = mech/"target/release/examples/array_fp32"
    host = mech/"hosts/gpu/src/array_aot/fp32/run.mm"
    src = ROOT/("multigrid-f32.mec" if grid else "nbody-f32.mec")
    shapes = {"B": [1, n**3]} if grid else {"P": [n, 3], "M": [n, 1]}
    ints = dict(size=n, iterations=steps) if grid else dict(count=n, iterations=steps)
    subprocess.run([driver, src, work, json.dumps(shapes), json.dumps(ints)], check=True)
    plan = json.loads((work/"plan.json").read_text())
    check(plan["constants"], ints, "specialization")
    check(plan["output_shape"], [1, 1] if grid else [n, 3], "publication")
    check([p["name"] for p in plan["inputs"]], ["B"] if grid else ["P", "M", "delta"], "ports")
    for port in plan["inputs"]:
        check(port["element"], "f32", "precision")
        check(port["shape"], shapes.get(port["name"], []), "input geometry")
    subprocess.run(["clang++", *FLAGS, "-I", work, host, "-framework", "Foundation",
                    "-framework", "Metal", "-o", work/"run"], check=True)
    return dict(source=src.name, source_sha256=file_digest(src), host_sha256=file_digest(host),
                driver_sha256=file_digest(driver), cpu_sha256=file_digest(work/"kernels.hpp"),
                metal_sha256=file_digest(work/"kernels.metal"), binary_sha256=file_digest(work/"run"),
                plan_sha256=file_digest(work/"plan.json"), kernels=plan["kernels"],
                schedule=plan["schedule"], words=plan["buffers"])


def input_grid(path, src, n):
    """Convert the original verified sparse NAS right hand side in bounded memory."""
    ref = next(r for r in archive("apple-m1-grid-layout/multigrid")["runs"] if r["n"] == n)
    check(src.stat().st_size, n**3 * 8, "grid bytes")
    check(file_digest(src), ref["input_sha256"], "NAS input")
    zeros = bytes(1 << 18)
    with src.open("rb") as f, path.open("wb") as dest:
        for chunk in iter(lambda: f.read(len(zeros)), b""):
            if chunk == zeros:
                dest.seek(len(chunk)//2, 1)
            else:
                values = array("d", chunk)
                converted = array("f", values)
                check(values == converted, True, "exact FP32 RHS")
                converted.tofile(dest)
        dest.truncate(n**3*4)


def input_stream(path, n, weights=None):
    data = array("f", (i*j for i in range(n) for j in (1, 2, 3)))
    data.extend([1.0]*n if weights is None else weights)
    data.append(0.01)
    path.write_bytes(data.tobytes())


def drift(result, reference):
    check(len(result), len(reference), "position count")
    diff = [abs(a-b) for a, b in zip(result, reference)]
    return dict(max_abs=max(diff), relative_l2=math.sqrt(
        math.fsum(d*d for d in diff)/math.fsum(x*x for x in reference)))


def call(work, target, grid, frame):
    save = [] if grid else [work/(target+".bin")]
    start = now()
    with frame.open("rb") as f:
        raw = subprocess.check_output([work/"run", target, work/"kernels.metal", "1", *save],
                                      stdin=f, timeout=600)
    row = dict(json.loads(raw), started=start, ended=now())
    check(row["target"], "cpu4" if target == "cpu" else "Apple M1", "target")
    elapsed = checked_time(row["seconds"])
    if target == "metal":
        if checked_time(row["device_seconds"]) > elapsed or row["submissions"] <= 0:
            raise ValueError("invalid Metal timings")
    if save:
        check(file_digest(save[0]), row["sha256"], "worker output")
    return row


def cases(grid):
    if grid:
        for label, (n, steps) in GRIDS.items():
            yield label, n, steps
    else:
        for n, steps in STUDY.items():
            yield str(n), n, steps//10


def run(args):
    grid = args.workload == "multigrid"
    selected = list(cases(grid))
    if args.cases:
        unknown = set(args.cases).difference(label for label, _, _ in selected)
        if unknown:
            raise ValueError(f"unknown cases {sorted(unknown)}")
    folder = args.work/args.workload
    folder.mkdir(parents=True, exist_ok=False)
    meta = dict(machine=output(["sysctl", "-n", "machdep.cpu.brand_string"]),
                os=platform.platform(), power=output(["pmset", "-g", "batt"]).splitlines()[0],
                compiler=output(["clang++", "--version"]).splitlines()[0], flags=FLAGS,
                workload=args.workload, workers=4, started=now(), runs=[])
    check(sys.byteorder, "little", "host order")
    for index, (label, n, steps) in enumerate(selected):
        if args.cases and label not in args.cases:
            continue
        work = folder/label
        build = compile_case(args.mech, work, grid, n, steps)
        frame = work/"input.bin"
        if grid:
            input_grid(frame, args.reference/label/"rhs.bin", n)
            ref = next(r for r in archive("apple-m1-grid-layout/multigrid")["runs"]
                       if r["dataset"] == label)
        else:
            input_stream(frame, n)
            strict = args.reference/"strict"
            check(file_digest(strict), archive("apple-m1-ordered-scans/nbody")
                  ["builds"]["strict"]["executable_sha256"], "strict reference binary")
            run_c(None, strict, [n, steps, 1], 4, work)
            positions = array("d", (work/"positions.bin").read_bytes())
        check(build["words"][0]*4, frame.stat().st_size, "input size")
        row = dict(label=label, n=n, steps=steps, build=build, input_sha256=file_digest(frame), launches=[])
        meta["runs"].append(row)
        if not grid:
            row["reference_sha256"] = file_digest(work/"positions.bin")
        for target in TARGETS[::(-1)**index]:
            print(now(), label, target, flush=True)
            sample = call(work, target, grid, frame)
            if grid:
                sample["relative_error"] = abs(sample["rms"]/ref["reference"] - 1)
            else:
                sample.update(drift(array("f", (work/(target+".bin")).read_bytes()), positions))
            row["launches"].append(sample)
            temp = folder/"output.tmp"
            temp.write_text(json.dumps(meta, indent=2, allow_nan=False)+"\n")
            temp.replace(folder/"output.json")
            print(round(sample["seconds"], 5), sample["sha256"][:12],
                  sample.get("relative_error", sample.get("relative_l2")), flush=True)
            check(sample["sha256"], row["launches"][0]["sha256"], "CPU/GPU FP32 fields")
            check(sample["rms"], row["launches"][0]["rms"], "FP32 residual")
    print(now(), "finished", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workload", choices=["nbody", "multigrid"])
    parser.add_argument("--cases", nargs="+", help="run just the selected sizes or classes")
    for name in ("mech", "work", "reference"):
        parser.add_argument("--"+name, required=True, type=lambda x: Path(x).resolve())
    args = parser.parse_args()
    run(args)
