"""Run the same checked 19-line recurrence on a four-worker CPU and Metal."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import struct
import subprocess
import tempfile
import time

import array_cpu
import baseline_cpu as cpu
from draft16_suite import archive, check
from multigrid_order_check import vm_counters
from nbody_report import STUDY
from run import ROOT, digest, file_digest

SOURCE = ROOT / "nbody-openmp.mec"
CONTROL = "apple-m1-ordered-scans/nbody"
GPU = ROOT / "m1/gpu"
ORIGINAL = ROOT / "results/apple-m1-nbody-portability"
MIN_PAIRS = 10
MAX_PAIRS = 24


def extra_order(kernel, n, pairs=MIN_PAIRS):
    """Continue the original alternating pairs without counting them twice."""
    order = ["mech", "native"]
    if list(STUDY).index(n) % 2:
        order.reverse()
    first = 2 if kernel == "cpu" else 1
    return [side for i in range(first, pairs) for side in (order[::-1] if i % 2 else order)]


def precise(calls):
    """Only stop at a complete block with equal numbers in both launch orders."""
    if len(calls) < 2*MIN_PAIRS or len(calls) % 4:
        return False
    for side in ("mech", "native"):
        values = [cpu.checked_time(c["seconds"]) for c in calls if c["side"] == side]
        check(len(values), len(calls)//2, "paired calls")
        if cpu.rse(values) >= 0.03:
            return False
    return True


def check_extension(report, item, original, previous):
    """Match the actual timed artifacts even across later repository revisions."""
    check(report["driver_sha256"], archive("apple-m1-nbody-portability/recompiled")["driver_sha256"],
          "driver that reproduced the CPU objects and Metal shaders")
    for key in ("cpu", "system", "power", "cfal", "gcc", "kernel", "workers", "source",
                "source_sha256"):
        check(report[key], original[key], key)
    for key in ("n", "steps", "input_sha256", "frame_sha256", "output_sha256"):
        check(item[key], previous[key], key)
    if report["kernel"] == "cpu":
        check(report["native_sha256"], original["native_sha256"], "strict executable")
        for key in ("program", "source_sha256", "host_sha256", "objects", "layout"):
            check(item["build"][key], previous["build"][key], key)
    else:
        for key in ("host_sha256", "arithmetic_sha256", "control_sha256", "runner_sha256",
                    "dense_host_sha256", "dense_control_sha256", "dense_runner_sha256"):
            check(report.get(key), original.get(key), key)
        for key in ("shaders", "pair_block", "scratch"):
            check(item[key], previous[key], key)


def schedule(args, report, item, initial):
    """Checkpoint each successful full trajectory and resume only a matching prefix."""
    if not args.complete_ten:
        for side in initial:
            yield side
            cpu.save(args, report)
        return
    kernel, n = args.kernel, item["n"]
    rel = Path("cpu.json") if kernel == "cpu" else Path(str(n))/"gpu.json"
    origin = ORIGINAL/rel
    original = json.loads(origin.read_text())
    previous, = [r for r in original["runs"] if r["n"] == n]
    check_extension(report, item, original, previous)
    check([s["side"] for s in previous["launches"]], initial, "archived order")
    report["extends_sha256"] = file_digest(origin)
    path = args.work/(kernel+".json")
    sides = extra_order(kernel, n, MAX_PAIRS)
    remaining_rows = []
    if path.exists():
        saved = json.loads(path.read_text())
        for key in ("extends_sha256", "mech_revision", "driver_sha256"):
            check(saved[key], report[key], key)
        report["started_utc"] = saved["started_utc"]
        # An earlier size may still need more pairs when later sizes have
        # finished. Keep the untouched suffix in every atomic checkpoint.
        remaining_rows = saved["runs"][len(report["runs"]):]
        for old in saved["runs"]:
            if old["n"] != n:
                continue
            check_extension(report, item, saved, old)
            calls = old["launches"]
            check([c["side"] for c in calls], sides[:len(calls)], "repeat prefix")
            for call in calls:
                check(call["output_sha256"], item["output_sha256"], "saved positions")
                cpu.checked_time(call["seconds"])
            if len(calls) == len(sides) or precise(previous["launches"] + calls):
                item.update(old)
                return
            item["launches"].extend(calls)
            if kernel == "cpu":
                # The Rust executable embeds the temporary link path. Track
                # link boundaries while requiring identical objects and host.
                item["previous_links"] = old.get("previous_links", []) + [
                    dict(end=len(calls), worker_sha256=old["build"]["worker_sha256"])]
    for side in sides[len(item["launches"]):]:
        started = datetime.now(timezone.utc).isoformat()
        print(started, kernel, n, side, "additional launch", len(item["launches"])+1, flush=True)
        yield side
        call = item["launches"][-1]
        call.update(started_utc=started, ended_utc=datetime.now(timezone.utc).isoformat())
        tmp = path.with_suffix(".tmp")
        checkpoint = dict(report, runs=report["runs"]+remaining_rows)
        tmp.write_text(json.dumps(checkpoint, indent=2, allow_nan=False)+"\n")
        tmp.replace(path)
        if precise(previous["launches"] + item["launches"]):
            break


def dense_control(n):
    # Keep the same 128 MiB limit as the compiler's term buffer.
    return n*n*24 <= 128 << 20


def inputs(n, steps):
    return dict(P=dict(shape=[n, 3], values=[float(i*j) for i in range(n) for j in (1, 2, 3)]),
                M=dict(shape=[n, 1], values=[1.0] * n), delta=0.01,
                count=dict(u64=n), iterations=dict(u64=steps))


def prepare(args):
    ref = archive(CONTROL)
    check(file_digest(SOURCE), ref["mech_source_sha256"], "Mech source")
    args.driver = args.mech / "target/release/examples/fused_qualification"
    args.work.mkdir(parents=True, exist_ok=True)
    report = cpu.metadata(args, 4 if args.kernel == "cpu" else 0)
    check(report["cpu"], ref["cpu"], "CPU")
    report.update(source=SOURCE.name, source_sha256=file_digest(SOURCE),
                  driver_sha256=file_digest(args.driver))
    return report, ref


def launch(item, side, fn):
    before = vm_counters()
    start = time.perf_counter()
    seconds, buf = fn()
    wall = time.perf_counter() - start
    after = vm_counters()
    check(len(buf), item["n"]*24, "output size")
    check(digest(buf), item["output_sha256"], "ordered positions")
    row = dict(side=side, seconds=cpu.checked_time(seconds), process_seconds=wall,
               output_sha256=digest(buf), vm_pages={k: after[k]-before[k] for k in before})
    item["launches"].append(row)
    print(item["n"], side, seconds, row["output_sha256"][:10], flush=True)


def make_item(ref):
    n, steps = ref["n"], ref["steps"]
    check(steps, STUDY[n], "trajectory")
    data = inputs(n, steps)
    sha = digest(json.dumps(data, sort_keys=True).encode())
    check(sha, ref["input_sha256"], "generated input")
    check(ref["mech_sha256"], ref["strict_sha256"], "reference")
    return data, dict(n=n, steps=steps, input_sha256=sha,
                      output_sha256=ref["strict_sha256"], launches=[])


def run_cpu(args):
    report, ref = prepare(args)
    strict = args.native / "strict"
    report["native_sha256"] = file_digest(strict)
    check(report["native_sha256"], ref["builds"]["strict"]["executable_sha256"], "strict C")
    for i, row in enumerate(ref["runs"]):
        data, item = make_item(row)
        report["runs"].append(item)
        with tempfile.TemporaryDirectory(dir=args.work) as path:
            tmp = Path(path)
            shapes = {k: data[k]["shape"] for k in ("P", "M")}
            worker, build = array_cpu.build(args.driver, tmp, SOURCE, shapes, 4)
            item["build"] = build
            layout = build["layout"]
            buf = array_cpu.frame(layout, data)
            item["frame_sha256"] = digest(buf)
            check(layout["schedule"], "stream-reduce", "CPU schedule")

            def mech():
                cmd = [worker, str(layout["output_bytes"]), str(layout["scratch_bytes"]), "4", "0"]
                out = subprocess.check_output(cmd, input=buf, timeout=600)
                return struct.unpack_from("<d", out)[0], out[8:]

            def native():
                with tempfile.TemporaryDirectory(dir=tmp) as folder:
                    out, _ = cpu.run_c(args, strict, [item["n"], item["steps"], 1], 4, folder)
                    return float(out), (Path(folder)/"positions.bin").read_bytes()

            order = ["mech", "native"][::(-1)**i]
            for side in schedule(args, report, item, order + order[::-1]):
                launch(item, side, mech if side == "mech" else native)
                if args.complete_ten:
                    item["launches"][-1]["executable_sha256"] = file_digest(worker if side == "mech" else strict)


def metal_control(metal, n, layout):
    # This handwritten shader uses the pinned baseline's positions, masses
    # and integration equation. Share the verified arithmetic and input ABI.
    # Use a direct loop for large grids and materialize all directed
    # interactions when they fit, to expose more independent threads.
    check([(p["name"], p["offset"]) for p in layout["inputs"]],
          [("P", 0), ("M", 24*n), ("delta", 32*n), ("count", 32*n+8),
           ("iterations", 32*n+16)], "Metal control ABI")
    lib = (metal/"binary64.metal").read_text()
    control = (GPU/"NBody.metal").read_text()
    scratch = n*96+4
    if dense_control(n):
        control += (GPU/"NBodyDense.metal").read_text()
        scratch += n*n*24
    return dict(source=lib + f"\n#define N {n}u\n" + control,
                layout=dict(layout, scratch_bytes=scratch), pair_block=0,
                count_offset=32*n+8, turns_offset=32*n+16)


def make_plans(args, metal, tmp, n):
    shapes = dict(P=[n, 3], M=[n, 1])
    subprocess.run([args.driver, SOURCE, tmp, "metal-f64", json.dumps(shapes)],
                   stdout=subprocess.DEVNULL, check=True)
    plan = json.loads((tmp/"plan.json").read_text())
    check(plan["layout"]["schedule"], "metal-ordered-stream", "schedule")
    check(plan["layout"]["output_shape"], [n, 3], "shape")
    return {"mech": plan, "native": metal_control(metal, n, plan["layout"])}


def gpu_call(binary, tmp, plans, side, buf, item):
    plan = plans[side]
    stats = tmp/"stats.json"
    stats.unlink(missing_ok=True)
    if side == "native" and dense_control(item["n"]):
        path = tmp/"dense.metal"
        path.write_text(plan["source"])
        command = [tmp/"dense", str(item["n"]), path, stats]
    else:
        path = tmp/(side+".json")
        path.write_text(json.dumps(plan))
        command = [binary, path, stats]

    def run():
        out = subprocess.check_output(command, input=buf, timeout=7200)
        info = json.loads(stats.read_text())
        check(info["paired"], side == "mech", "selected Metal path")
        check(info["device"], "Apple M1", "Metal device")
        return info["seconds"], out

    launch(item, side, run)
    item["launches"][-1].update(json.loads(stats.read_text()))


def run_gpu(args):
    report, ref = prepare(args)
    metal = args.mech/"hosts/gpu/src/array_aot/metal"
    report.update(host_sha256=file_digest(metal/"MetalStream.swift"),
                  arithmetic_sha256=file_digest(metal/"binary64.metal"),
                  control_sha256=file_digest(ROOT/"m1/gpu/NBody.metal"))
    with tempfile.TemporaryDirectory(dir=args.work) as path:
        tmp = Path(path)
        runner = tmp/"stream"
        subprocess.run(["swiftc", "-O", "-parse-as-library", metal/"MetalStream.swift",
                        "-o", runner], check=True)
        report["runner_sha256"] = file_digest(runner)
        for i, row in enumerate(reversed(ref["runs"])):
            if row["n"] != args.size:
                continue
            data, item = make_item(row)
            n = item["n"]
            if dense_control(n):
                subprocess.run(["swiftc", "-O", "-parse-as-library", GPU/"NBodyDense.swift",
                                "-o", tmp/"dense"], check=True)
                report.update(dense_host_sha256=file_digest(GPU/"NBodyDense.swift"),
                              dense_runner_sha256=file_digest(tmp/"dense"),
                              dense_control_sha256=file_digest(GPU/"NBodyDense.metal"))
            plans = make_plans(args, metal, tmp, n)
            buf = array_cpu.frame(plans["mech"]["layout"], data)
            item.update(frame_sha256=digest(buf), pair_block=plans["mech"]["pair_block"],
                        shaders={k:digest(v["source"].encode()) for k,v in plans.items()},
                        scratch={k:v["layout"]["scratch_bytes"] for k,v in plans.items()})
            report["runs"].append(item)
            for side in schedule(args, report, item, ["mech", "native"][::(-1)**i]):
                print("Starting Metal", n, side, time.ctime(), flush=True)
                gpu_call(runner, tmp, plans, side, buf, item)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kernel", choices=["cpu", "gpu"])
    parser.add_argument("--complete-ten", action="store_true",
                        help="reach ten pairs, then add balanced pairs until both RSEs are below 3%% "
                             "or 24 pairs are recorded, in a separate work directory")
    parser.add_argument("--size", type=int, choices=STUDY,
                        help="rerun one GPU size directly into its --work subdirectory")
    parser.add_argument("--native", type=lambda p: Path(p).resolve())
    for key in ("mech", "work"):
        parser.add_argument("--"+key, type=lambda p: Path(p).resolve(), required=True)
    args = parser.parse_args()
    if args.kernel == "cpu":
        if args.native is None or args.size:
            parser.error("CPU runs need --native and use all sizes")
        run_cpu(args)
    elif args.size:
        run_gpu(args)
    else:
        for n in reversed(STUDY):
            selected = argparse.Namespace(**vars(args))
            selected.size = n
            selected.work = args.work/str(n)
            run_gpu(selected)


if __name__ == "__main__":
    main()
