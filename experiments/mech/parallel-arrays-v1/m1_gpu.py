"""Compare one unchanged Mech FP32 source on Metal against native GPU attention."""

import argparse
import json
import math
import platform
import statistics
import struct
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import array_cpu
from attention_order_check import SOURCE, inputs
from run import ROOT, digest, file_digest

ARCHIVE = ROOT / "results/apple-m1-packed-rows/order.json"
STUDY = ROOT / "results/apple-m1-full/attention.json"
TOLERANCE = 2e-6


def summary(seconds, samples):
    if (len(seconds) != samples or samples < 1 or
            any(type(t) not in (int, float) or not math.isfinite(t) or t <= 0 for t in seconds)):
        raise ValueError("invalid wall time or sample count")
    mean = statistics.fmean(seconds)
    rse = statistics.stdev(seconds) / math.sqrt(samples) / mean if samples > 1 else None
    return dict(mean_seconds=mean, relative_se=rse)


def check(outputs, cells):
    """Check every cell on all three paths. Never let NaNs pass a max test."""
    if any(len(buf) != 4 * cells for buf in outputs.values()):
        raise ValueError("wrong output byte count")
    cm = cn = mn = 0.0
    streams = [struct.iter_unpack("<f", outputs[name]) for name in ("cpu", "mech", "native")]
    for i, ((c,), (m,), (n,)) in enumerate(zip(*streams, strict=True)):
        if not (math.isfinite(c) and math.isfinite(m) and math.isfinite(n)):
            raise ValueError(f"nonfinite cell {i}: CPU {c}, Mech GPU {m}, native GPU {n}")
        cm = max(cm, abs(c - m))
        cn = max(cn, abs(c - n))
        mn = max(mn, abs(m - n))
    return dict(cpu_mech=cm, cpu_native=cn, mech_native=mn)


def measure(args, folder, n, d, prior, row):
    payload = inputs(n, d, args.mixed)[0]
    row["input_sha256"] = digest(payload)
    if prior and row["input_sha256"] != prior["input_sha256"]:
        raise ValueError("input differs from the archived CPU study")
    width = 4 * n * d
    shapes = {name: [n, d] for name in "QKV"}
    data = {k: dict(shape=shapes[k], bytes=payload[i*width:(i+1)*width]) for i, k in enumerate("QKV")}
    # A single cold call is sufficient. The CPU path is only a correctness oracle.
    cpu = folder / "cpu"
    cpu.mkdir()
    build, _, reference = array_cpu.execute(args.driver, cpu, SOURCE.stem, dict(data, count={"u64": n}), 0)
    row["cpu_objects"] = {k: obj["object_sha256"] for k, obj in build["objects"].items()}
    row["output_sha256"] = dict(cpu=digest(reference))
    if prior and row["output_sha256"]["cpu"] != prior["output_sha256"]["current"]:
        raise ValueError("CPU output differs from the archived CPU study")

    meta = json.loads(subprocess.check_output(
        [args.driver, SOURCE, folder, "metal", json.dumps(shapes)], timeout=120))
    if meta["profile"] != "metal" or meta["layout"]["output_shape"] != [n, d] or meta["layout"]["element"] != "f32":
        raise ValueError("wrong Metal profile or output layout")
    if meta != json.loads((folder / "plan.json").read_text()):
        raise ValueError("driver returned a different plan from the GPU manifest")
    if meta["schedule"]["kind"] != "stream" or len(meta["schedule"]["kernels"]) != 1:
        raise ValueError("expected a direct Mech streaming kernel")
    shader = meta["schedule"].pop("source")
    row.update(plan=meta, shader_sha256=digest(shader.encode()), plan_sha256=file_digest(folder / "plan.json"))
    (folder / "input.bin").write_bytes(payload)
    run = json.loads(subprocess.check_output(
        [args.runner, folder, str(n), str(d), str(args.samples)], timeout=600))
    row["runner"] = run
    outputs = dict(cpu=reference)
    for name in ("mech", "native"):
        outputs[name] = (folder / (name + ".bin")).read_bytes()
        row["output_sha256"][name] = digest(outputs[name])
    row["max_abs_error"] = check(outputs, n * d)
    if max(row["max_abs_error"].values()) > TOLERANCE:
        raise ValueError(f"FP32 disagreement {row['max_abs_error']}")
    stats = {name: summary(run[name], args.samples) for name in ("mech", "native")}
    ratio = stats["native"]["mean_seconds"] / stats["mech"]["mean_seconds"]
    gpu = {name: summary(run["gpu_seconds"][name], args.samples) for name in ("mech", "native")}
    gpu_ratio = gpu["native"]["mean_seconds"] / gpu["mech"]["mean_seconds"]
    precise = args.samples >= 10 and all(v["relative_se"] < .03 for v in stats.values())
    row.update(status="passed", precision_met=precise, stats=stats, relative_time=dict(mech=1.0, native=ratio),
               gpu_stats=gpu, relative_gpu_time=dict(mech=1.0, native=gpu_ratio))
    print(f"{n}x{d}  Mech 1.000x  native {ratio:.4f}x  max error {max(row['max_abs_error'].values()):.3g}",
          flush=True)


def run(args):
    study = json.loads(STUDY.read_text())
    source = file_digest(SOURCE)
    if study["mech_source_sha256"] != source:
        raise ValueError("use the original CPU benchmark source")
    mode = "mixed" if args.mixed else "uniform"
    prior = {(r["n"], r["d"]): r[mode] for r in json.loads(ARCHIVE.read_text())["runs"]}
    cases = [(r["n"], r["d"]) for r in study["runs"]] if args.full else [tuple(args.shape)]
    if args.full and list(prior) != cases:
        raise ValueError("inconsistent CPU benchmark shapes")
    label = "full" if args.full else f"{args.shape[0]}x{args.shape[1]}"
    args.work.mkdir(parents=True, exist_ok=True)
    path = args.work / f"attention-{label}-{mode}.json"
    report = dict(started_utc=datetime.now(timezone.utc).isoformat(), system=platform.platform(),
                  source_sha256=source, driver_sha256=file_digest(args.driver),
                  runner_sha256=file_digest(args.runner), cpu_archive_sha256=file_digest(ARCHIVE),
                  power=subprocess.check_output(["pmset", "-g", "batt"], text=True).splitlines()[0],
                  inputs=mode, samples=args.samples, max_abs_tolerance=TOLERANCE,
                  timing="Wall seconds for encoding, submitting and waiting with resident buffers",
                  ratio="mean native wall time / mean Mech GPU wall time", runs=[])
    for n, d in cases:
        row = dict(n=n, d=d)
        report["runs"].append(row)
        with tempfile.TemporaryDirectory(dir=args.work) as folder:
            try:
                measure(args, Path(folder), n, d, prior.get((n, d)), row)
            except (ValueError, OSError, subprocess.SubprocessError, KeyError) as exc:
                row.update(status="failed", error=str(exc))
                print(f"{n}x{d}  failed: {exc}", flush=True)
        path.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    if any(row["status"] != "passed" for row in report["runs"]):
        raise SystemExit(f"Unscored cases in {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("driver", "runner", "work"):
        parser.add_argument("--" + key, required=True, type=lambda p: Path(p).resolve())
    shape = parser.add_mutually_exclusive_group()
    shape.add_argument("--full", action="store_true", help="run the four published sizes")
    shape.add_argument("--shape", type=int, nargs=2, metavar=("N", "D"), default=(256, 64))
    parser.add_argument("--mixed", action="store_true", help="use the archived nonuniform controls")
    parser.add_argument("--samples", type=int, default=10)
    args = parser.parse_args()
    n, d = args.shape
    if args.samples < 1 or min(n, d) < 1 or n * d > 16_777_216:
        parser.error("expected positive sample count and dimensions within the array profile")
    run(args)
