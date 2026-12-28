"""Replay full single-worker inputs with archived native executables and fresh times."""
import argparse
from collections import Counter
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import tempfile

import array_cpu
import attention_order_check as att
import baseline_cpu as cpu
import grid
import hull_order_check as hull
from multigrid_order_check import vm_counters
from qualify import generate_points
from run import ROOT, digest, file_digest
from scan_controls import points as small_clouds

RECURSIVE_HULL = "quickhull-recursive-packed.mec"


def archive(name):
    return json.loads((ROOT / "results" / (name + ".json")).read_text())


def check(value, expected, label):
    if value != expected:
        raise ValueError(f"{label} changed: {value} != {expected}")


def nbody(args, tmp, row, index):
    n, steps = row["n"], row["steps"]
    data = dict(P=dict(shape=[n, 3], values=[float(i*j) for i in range(n) for j in (1, 2, 3)]),
                M=dict(shape=[n, 1], values=[1.0] * n), delta=0.01,
                count=dict(u64=n), iterations=dict(u64=steps))
    check(digest(json.dumps(data, sort_keys=True).encode()), row["input_sha256"], "initial data")
    exe = args.native / "strict"
    ref = archive("apple-m1-ordered-scans/nbody")
    check(file_digest(exe), ref["builds"]["strict"]["executable_sha256"], "strict C")
    check(row["strict_sha256"], row["mech_sha256"], "archived strict positions")
    item = dict(dataset=n, steps=steps, input_sha256=row["input_sha256"],
                native_sha256=file_digest(exe), output_sha256=row["strict_sha256"],
                order=["mech", "native"] if index % 2 == 0 else ["native", "mech"])
    for side in item["order"]:
        print(n, side, flush=True)
        if side == "mech":
            meta, times, buf = array_cpu.execute(args.driver, tmp, "nbody-openmp", data, 0, 1)
            item["build"] = meta
        else:
            out, _ = cpu.run_c(args, exe, [n, steps, 1], 1, tmp)
            times, buf = [float(out)], (tmp / "positions.bin").read_bytes()
        check(digest(buf), row["strict_sha256"], "final positions")
        item[side] = [cpu.checked_time(t) for t in times]
    return item


def attention(args, tmp, row, index):
    n, d = row["n"], row["d"]
    exe = args.native / "flash"
    ref = archive("apple-m1-attention-draft16/cpu-1")
    check(file_digest(exe), ref["native"]["executable_sha256"], "tiled C")
    worker, meta = array_cpu.build(args.driver, tmp, att.SOURCE, {k: [n, d] for k in "QKV"}, 1)
    payload, text = att.inputs(n, d, False)
    check(digest(payload), row["uniform"]["input_sha256"], "attention input")
    item = dict(dataset=f"{n}x{d}", build=meta, input_sha256=digest(payload),
                native_sha256=file_digest(exe), order=["mech", "native"][::(-1)**index])
    outputs = {}
    for side in item["order"]:
        times, buf = (att.mech_call(worker, meta, payload, n, d, 3) if side == "mech"
                      else att.neon_call(exe, tmp, text, n, d, 1, 3))
        check(len(times), 3, "call count")
        check(digest(buf), row["uniform"]["output_sha256"][side], "attention result")
        item[side] = [cpu.checked_time(t) for t in times]
        outputs[side] = buf
    item["max_abs_error"] = att.compare_outputs(outputs["mech"], outputs["native"])
    item["output_sha256"] = {k: digest(v) for k, v in outputs.items()}
    return item


def hull_controls(worker, tmp):
    """Check every ordered output against the previously cross-checked small cases."""
    reference = archive("apple-m1-ordered-scans/controls")["quickhull"]
    results = []
    for (kind, n, buf), expected in zip(small_clouds(), reference, strict=True):
        with tempfile.TemporaryDirectory(dir=tmp) as path:
            subprocess.check_output([worker, str(n), "0"], cwd=path, input=buf, timeout=30)
            out = (Path(path) / "mech-0.bin").read_bytes()
        actual = dict(kind=kind, n=n, input_sha256=digest(buf), ordered_sha256=digest(out))
        check(actual, expected, f"{kind} {n} points")
        results.append(actual)
    return results


def quickhull(args, tmp, row, index):
    name, n = row["dataset"], row["n"]
    ref = archive("apple-m1-baselines/hull-mech")
    args.pbbs, args.samples, args.inputs = args.native / "hull", 2, tmp
    check(file_digest(args.pbbs), ref["executable_sha256"], "PBBS")
    folder = tmp / name
    folder.mkdir()
    points = folder / "points.bin"
    generate_points(args.native / "gen_points", name, n, points)
    check(file_digest(points), row["input_sha256"], "point cloud")
    config = dict(P=dict(file=str(points), packed_le="u32", shape=[n, 2]), count=dict(u64=n))
    worker, build = cpu.link_worker(args, tmp, "packed_hull_worker.rs", ROOT / RECURSIVE_HULL,
                                    config, lambda meta: cpu.check_hull_layout(meta, packed=True))
    meta = json.loads((tmp / "entry.metadata.json").read_text())
    order = ["mech", "native"][::(-1)**index]
    item = dict(dataset=name, n=n, build=build, source=RECURSIVE_HULL,
                input_sha256=row["input_sha256"], native_sha256=file_digest(args.pbbs),
                output_sha256=row["optimized_sha256"], count=row["optimized_count"],
                scans=dict(Counter(s["kind"] for s in meta["indexed_scans"])),
                recursive_frames=meta["recursive_frames"], stack_bytes=meta["stack_bytes"],
                order=order + order[::-1], launches=[], native=[], mech=[])
    if index == 0:
        item["controls"] = hull_controls(worker, tmp)
    for trial, side in enumerate(item["order"]):
        print(name, trial + 1, side, flush=True)
        # A new directory per launch prevents a stale output satisfying the next check.
        with tempfile.TemporaryDirectory(dir=folder) as cwd:
            before = vm_counters()
            call = hull.measure(args, worker, row, Path(cwd), "pbbs" if side == "native" else side)
            after = vm_counters()
        call["vm_pages"] = {k: after[k]-before[k] for k in before}
        item["launches"].append(call)
        item[side].extend(call["seconds"])
    item["peak_payload_bytes"] = max(c["peak_bytes"] for c in item["launches"]
                                     if c["program"] == "mech")
    return item


def multigrid(args, tmp, row, index):
    name, n, steps = row["dataset"], row["n"], row["steps"]
    nas = args.native / f"mg.{name}.x"
    check(file_digest(nas), row["executable_sha256"], "NAS")
    rhs = tmp / "rhs.bin"
    # The instrumented Fortran initializer exports the exact grid before its timer.
    out, _ = cpu.run_c(args, nas, [], 1, tmp)
    check(file_digest(rhs), row["input_sha256"], "grid")
    (line,) = [s for s in out.splitlines() if "CFAL_TIME" in s]
    _, seconds, residual = line.split()
    check(float(residual), row["optimized_residual"], "NAS residual")
    if "VERIFICATION SUCCESSFUL" not in out:
        raise ValueError("NAS validation failed")
    config = dict(B=dict(file=str(rhs), packed_le="f64", shape=[1, n**3]),
                  size=dict(u64=n), iterations=dict(u64=steps))
    source = ROOT / (args.source + ".mec")
    worker, build = cpu.link_worker(args, tmp, "grid_worker.rs", source, config, grid.check_layout)
    meta = json.loads((tmp / "entry.metadata.json").read_text())
    print(name, "linked", build["object_sha256"], flush=True)
    with rhs.open("rb") as stream:
        call = subprocess.check_output([worker, str(n), str(steps), "1"], stdin=stream, text=True,
                                       cwd=tmp, timeout=1800)
    _, elapsed, actual, peak = call.split()
    if not math.isclose(float(actual), float(residual), rel_tol=1e-8, abs_tol=0):
        raise ValueError(f"NAS residual mismatch: {actual} vs {residual}")
    return dict(dataset=name, n=n, steps=steps, build=build, input_sha256=row["input_sha256"],
                native_sha256=file_digest(nas), order=["native", "mech"], source=source.name,
                native=[cpu.checked_time(float(seconds))], mech=[cpu.checked_time(float(elapsed))],
                residual=float(actual), reference=float(residual), peak_payload_bytes=int(peak),
                phases=len(meta["numeric_phases"]))


WORK = {"nbody": (nbody, "apple-m1-ordered-scans/nbody"),
        "attention": (attention, "apple-m1-attention-draft16/cpu-1"),
        "quickhull": (quickhull, "apple-m1-baselines/hull-mech"),
        "multigrid": (multigrid, "apple-m1-full/grid-mech")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kernel", choices=WORK)
    for name in ("native", "work", "mech"):
        parser.add_argument("--" + name, type=lambda p: Path(p).resolve(), required=True)
    parser.add_argument("--source", default="multigrid", choices=("multigrid", "multigrid-compact", "multigrid-typed", "multigrid-stencil", "multigrid-periodic"))
    parser.add_argument("--only", nargs="+")
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    measure, archive_name = WORK[args.kernel]
    key = "fused" if args.kernel in ("nbody", "attention") else "polybench"
    args.driver = args.mech / f"target/release/examples/{key}_qualification"
    report = cpu.metadata(args, 1)
    report.update(driver_sha256=file_digest(args.driver), reference=archive_name,
                  compiler_diff=digest(subprocess.check_output(["git", "diff", "HEAD"], cwd=args.mech)))
    for index, row in enumerate(archive(archive_name)["runs"]):
        label = str(row.get("dataset", row.get("n")))
        if args.only and label not in args.only:
            continue
        print(args.kernel, label, flush=True)
        with tempfile.TemporaryDirectory(dir=args.work) as folder:
            before = vm_counters()
            item = measure(args, Path(folder), row, index)
            after = vm_counters()
        item.update(page_size=os.sysconf("SC_PAGE_SIZE"), vm_pages={k: after[k]-before[k] for k in before})
        item["ratio"] = statistics.mean(item["native"])/statistics.mean(item["mech"])
        print(item["dataset"], item["ratio"], item["vm_pages"], flush=True)
        report["runs"].append(item)
        cpu.save(args, report)


if __name__ == "__main__":
    main()
