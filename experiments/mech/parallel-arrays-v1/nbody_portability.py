"""Run the same checked 19-line recurrence on a four-worker CPU and Metal."""
import argparse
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
            for side in order + order[::-1]:
                launch(item, side, mech if side == "mech" else native)
                cpu.save(args, report)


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
            for side in ["mech", "native"][::(-1)**i]:
                print("Starting Metal", n, side, time.ctime(), flush=True)
                gpu_call(runner, tmp, plans, side, buf, item)
                cpu.save(args, report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kernel", choices=["cpu", "gpu"])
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
