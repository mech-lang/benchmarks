"""Compare the unchanged FP32 program with tiled C on one and four M1 workers."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import tempfile

import array_cpu
from attention_order_check import SOURCE, compare_outputs, inputs, mech_call, neon_call
from baseline_cpu import REVISION, build_attention, metadata, output
from m1_gpu import ARCHIVE, STUDY, summary
from run import ROOT, digest, file_digest

MODES = ("uniform", "mixed")
SAMPLES = 3
BATCH = 4  # fresh process pairs, equally many launches in either order
LIMIT = 3 * BATCH
GPU = ROOT / "results/apple-m1-metal"


def stats(pairs):
    return {key: summary([t for pair in pairs for t in pair[key]], SAMPLES * len(pairs))
            for key in ("mech", "native")}


def precise(means):
    return all(s["relative_se"] < 0.03 for s in means.values())


def measure(worker, build, native, tmp, prior, mode, reverse):
    n, d = prior["n"], prior["d"]
    workers = build["layout"]["workers"]
    payload, text = inputs(n, d, mode == "mixed")
    input_hash = digest(payload)
    expected = prior[mode]
    if input_hash != expected["input_sha256"]:
        raise ValueError("input hash changed")
    labels = {"mech": "current", "native": "neon"}
    pairs, buffers = [], {}
    # Increase the count only for a precision miss, irrespective of the winner.
    for i in range(LIMIT):
        order = list(labels)
        if (i + reverse) % 2:
            order.reverse()
        pair = dict(order=order)
        for key in order:
            if key == "native":
                times, buf = neon_call(native, tmp, text, n, d, workers, SAMPLES)
            else:
                times, buf = mech_call(worker, build, payload, n, d, SAMPLES)
            summary(times, SAMPLES)
            if len(buf) != n * d * 4 or digest(buf) != expected["output_sha256"][labels[key]]:
                raise ValueError(f"{key} output differs from the one-worker archive")
            buffers[key] = buf
            pair[key] = times
        pairs.append(pair)
        if len(pairs) % BATCH == 0:
            means = stats(pairs)
            ratio = means["native"]["mean_seconds"] / means["mech"]["mean_seconds"]
            rse = max(s["relative_se"] for s in means.values())
            print(f"{workers}w {n}x{d} {mode} {len(pairs)*SAMPLES} calls, native {ratio:.4f}x, "
                  f"max RSE {rse:.2%}", flush=True)
            if precise(means):
                break

    return dict(input_sha256=input_hash,
                output_sha256={k: digest(v) for k, v in buffers.items()},
                max_abs_error=compare_outputs(buffers["mech"], buffers["native"]),
                pairs=pairs, stats=means, native_relative_time=ratio, precision_met=precise(means))


def check_shader(driver, folder, shapes, records):
    raw = subprocess.check_output([driver, SOURCE, folder, "metal", json.dumps(shapes)])
    plan = json.loads(raw)
    plan_hash = file_digest(folder / "plan.json")
    shader_hash = digest(plan["schedule"].pop("source").encode())
    for row in records:
        if (plan != row["plan"] or shader_hash != row["shader_sha256"]
                or plan_hash != row["plan_sha256"]):
            raise ValueError("Metal compiler output changed")
    return dict(plan_sha256=plan_hash, shader_sha256=shader_hash)


def save(path, data):
    pending = path.with_suffix(".tmp")
    pending.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    pending.replace(path)


def run(args):
    args.work.mkdir(parents=True, exist_ok=args.repeat_four)
    args.kernel = "attention"
    args.samples = SAMPLES
    args.driver = args.mech / "target/release/examples/fused_qualification"
    args.cc = ["gcc-16", "-isysroot", output(["xcrun", "--show-sdk-path"])]
    if output(["git", "rev-parse", "HEAD"], cwd=args.cfal) != REVISION:
        raise ValueError("wrong CFAL revision")
    subprocess.run(["git", "diff", "--exit-code", "HEAD", "--", "FlashAttention/baseline-cpu"],
                   cwd=args.cfal, check=True)
    source, driver = file_digest(SOURCE), file_digest(args.driver)
    archive = json.loads(ARCHIVE.read_text())
    study = json.loads(STUDY.read_text())
    reports = {mode: args.gpu / f"attention-full-{mode}.json" for mode in MODES}
    gpu = {mode: json.loads(path.read_text()) for mode, path in reports.items()}
    if any(r["source_sha256"] != source or r["driver_sha256"] != driver
           for r in gpu.values()) or study["mech_source_sha256"] != source:
        raise ValueError("need matching CPU and GPU source and compiler binaries")
    if args.repeat_four:
        first = json.loads((args.work / "cpu-4.json").read_text())
        exe = args.work / "attention/flash"
        control = first["native"]
        if (not first.get("finished_utc") or file_digest(exe) != control["executable_sha256"]
                or first["driver_sha256"] != driver or (args.work / "cpu-4-repeat.json").exists()):
            raise ValueError("repeat requires the completed first run and its binaries")
    else:
        exe, control = build_attention(args)
    for key in ("flags", "block", "mixed_controls", "main_sha256", "matmul_sha256", "neon_sha256"):
        if control[key] != study[key]:
            raise ValueError(f"changed reference control: {key}")
    for workers in ((4,) if args.repeat_four else (4, 1)):
        data = metadata(args, workers)
        data.update(source_sha256=source, driver_sha256=driver, native=control,
                    calls_per_launch=SAMPLES, archive_sha256=file_digest(ARCHIVE),
                    gpu_sha256={k: file_digest(p) for k, p in reports.items()})
        path = args.work / ("cpu-4-repeat.json" if args.repeat_four else f"cpu-{workers}.json")
        for i, prior in enumerate(archive["runs"]):
            n, d = prior["n"], prior["d"]
            shapes = {k: [n, d] for k in "QKV"}
            with tempfile.TemporaryDirectory(dir=args.work) as work:
                tmp = Path(work)
                worker, build = array_cpu.build(args.driver, tmp, SOURCE, shapes, workers)
                layout = build["layout"]
                if (layout["schedule"] != "row-products" or layout["element"] != "f32"
                        or layout["output_shape"] != [n, d] or build["source_sha256"] != source):
                    raise ValueError("unexpected array build")
                metal = check_shader(args.driver, tmp, shapes, [r["runs"][i] for r in gpu.values()])
                row = dict(n=n, d=d, metal=metal, worker_sha256=build["worker_sha256"],
                           objects={k: o["object_sha256"] for k, o in build["objects"].items()},
                           layout=layout, host_sha256=build["host_sha256"])
                data["runs"].append(row)
                for j, mode in enumerate(MODES):
                    row[mode] = measure(worker, build, exe, tmp, prior, mode, i + j + args.repeat_four)
                    save(path, data)
        if (file_digest(args.driver) != driver or file_digest(SOURCE) != source
                or file_digest(exe) != control["executable_sha256"]):
            raise ValueError("a binary or the source changed during measurement")
        data["finished_utc"] = datetime.now(timezone.utc).isoformat()
        save(path, data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("mech", "cfal", "work"):
        parser.add_argument("--" + key, type=lambda p: Path(p).resolve(), required=True)
    parser.add_argument("--repeat-four", action="store_true",
                        help="Rerun every four-worker pair with reversed starting order")
    parser.add_argument("--gpu", type=Path, default=GPU, help="Metal reports from this same binary")
    run(parser.parse_args())
