"""Rotate the old and new FP32 array executables and tiled C on matching inputs."""

import argparse
import json
import math
import os
import random
import struct
import subprocess
import tempfile
from pathlib import Path

import array_cpu
from baseline_report import verify
from run import ROOT, digest, file_digest

SOURCE = ROOT / "attention-f32.mec"
BASELINE = ROOT / "results/apple-m1-baselines/attention.json"
NAMES = ("previous", "current", "neon")


def rotations(mixed):
    # Each executable occupies each position once per input. The two
    # distributions together exercise every permutation at each shape.
    order = NAMES[::-1] if mixed else NAMES
    return [order[i:] + order[:i] for i in range(3)]


def inputs(n, d, mixed):
    if not mixed:
        return struct.pack("<f", 1.0) * (3 * n * d), None
    # The decimals printed for C are exact multiples of 2^-9. Q, K and V
    # each get a different contiguous slice of a deterministic byte stream.
    codes = random.Random(42).randbytes(3 * n * d)
    numbers = [(x - 128) / 512 for x in range(256)]
    words = [struct.pack("<f", x) for x in numbers]
    decimals = [f"{x} ".encode() for x in numbers]
    binary = bytearray()
    text = bytearray(f"{d} {n}\n".encode())
    for start in range(0, len(codes), 65536):
        chunk = codes[start:start + 65536]
        binary.extend(b"".join(words[x] for x in chunk))
        text.extend(b"".join(decimals[x] for x in chunk))
    return binary, text


def compile_worker(folder, driver, row):
    folder.mkdir()
    shapes = {name: [row["n"], row["d"]] for name in "QKV"}
    worker, meta = array_cpu.build(driver, folder, SOURCE, shapes, 1)
    layout = meta["layout"]
    if (meta["objects"] != row["objects"] or layout["schedule"] != "row-products"
            or layout["element"] != "f32" or layout["output_shape"] != shapes["Q"]):
        raise ValueError("different array objects or schedule")
    return worker, meta


def mech_call(worker, meta, payload, n, d, samples=2):
    layout = meta["layout"]
    width = 4 * n * d
    data = {k: dict(shape=[n, d], bytes=payload[i*width:(i+1)*width]) for i, k in enumerate("QKV")}
    cmd = [worker, str(layout["output_bytes"]), str(layout["scratch_bytes"]),
           str(layout["workers"]), str(samples)]
    frame = array_cpu.frame(layout, dict(data, count={"u64": n}))
    out = subprocess.check_output(cmd, input=frame, timeout=300)
    return list(struct.unpack_from(f"<{samples}d", out)), out[8*samples:]


def neon_call(exe, folder, text, n, d, workers=1, samples=2):
    args = [str(d), str(n), "128"] if text is None else ["128", "-io"]
    env = dict(os.environ, OMP_NUM_THREADS=str(workers), OMP_DYNAMIC="FALSE", OMP_THREAD_LIMIT=str(workers))
    with tempfile.TemporaryDirectory(dir=folder) as work:
        proc = subprocess.run([exe, *args], input=text, env=env, cwd=work, check=True,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=300)
        # In -io mode the reference prints the warm-up result on stderr
        # and whitespace on stdout before the timed calls.
        times = [float(t) for t in proc.stdout.split()]
        a = (Path(work) / "output-0.bin").read_bytes()
        if any((Path(work) / f"output-{i}.bin").read_bytes() != a for i in range(1, samples)):
            raise ValueError("non-repeatable C result")
        return times, a


def compare_outputs(mech, neon):
    maximum = 0.0
    for (x,), (y,) in zip(struct.iter_unpack("<f", mech), struct.iter_unpack("<f", neon), strict=True):
        if not math.isfinite(x) or not math.isfinite(y):
            raise ValueError("nonfinite result")
        maximum = max(maximum, abs(x - y))
    if maximum > 2e-6:
        raise ValueError(f"FP32 mismatch of {maximum}")
    return maximum


def measure(exe, folder, workers, row, mixed):
    n, d = row["n"], row["d"]
    payload, text = inputs(n, d, mixed)
    input_hash = digest(payload)
    if not mixed and input_hash != row["input_sha256"]:
        raise ValueError("study input mismatch")
    calls = []
    hashes = {}
    outputs = {}
    for order in rotations(mixed):
        seconds = {}
        for name in order:
            if name == "neon":
                times, buf = neon_call(exe, folder, text, n, d)
            else:
                times, buf = mech_call(*workers[name], payload, n, d)
            if len(times) != 2 or not all(math.isfinite(t) and t > 0 for t in times):
                raise ValueError("invalid times")
            key = "neon" if name == "neon" else "mech"
            if len(buf) != n * d * 4 or outputs.setdefault(key, buf) != buf:
                raise ValueError("output changed across runs or compilers")
            hashes[name] = digest(buf)
            seconds[name] = times
        calls.append(dict(order=order, seconds=seconds))
        print(n, d, "mixed" if mixed else "uniform", seconds, flush=True)
    if not mixed and (hashes["neon"] != row["optimized_sha256"] or hashes["current"] != row["output_sha256"]):
        raise ValueError("study output mismatch")
    return dict(input_sha256=input_hash, output_sha256=hashes,
                max_abs_error=compare_outputs(outputs["mech"], outputs["neon"]), calls=calls)


def run(work, old_driver, driver):
    old = json.loads(BASELINE.read_text())
    current = json.loads((work / "attention.json").read_text())
    for key in ("cpu", "system", "power", "workers", "cfal", "flags", "block", "main_sha256",
                "matmul_sha256", "neon_sha256", "mech_source_sha256"):
        if current[key] != old[key]:
            raise ValueError(f"changed control condition {key}")
    exe = work / "attention/flash"
    if current["executable_sha256"] != file_digest(exe) or current["driver_sha256"] != file_digest(driver):
        raise ValueError("current executable changed")
    report = dict(previous_driver_sha256=file_digest(old_driver), current_driver_sha256=file_digest(driver),
                  executable_sha256=file_digest(exe), workers=1, runs=[])
    for prior, row in zip(old["runs"], current["runs"], strict=True):
        verify("attention", current, row, "optimized")
        if (prior["n"], prior["d"]) != (row["n"], row["d"]):
            raise ValueError("study shapes differ")
        with tempfile.TemporaryDirectory(dir=work) as directory:
            folder = Path(directory)
            workers = {
                "previous": compile_worker(folder / "previous", old_driver, prior),
                "current": compile_worker(folder / "current", driver, row),
            }
            metadata = {k: {s: meta[s] for s in ("host_sha256", "worker_sha256", "layout")}
                        for k, (_, meta) in workers.items()}
            if metadata["previous"]["host_sha256"] != metadata["current"]["host_sha256"]:
                raise ValueError("array runner changed")
            trial = dict(n=row["n"], d=row["d"], builds=metadata)
            for kind in ("uniform", "mixed"):
                trial[kind] = measure(exe, folder, workers, row, kind == "mixed")
            report["runs"].append(trial)
            (work / "order.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="output directory from baseline_cpu.py --kernel attention --samples 2")
    parser.add_argument("previous_driver", type=Path)
    parser.add_argument("current_driver", type=Path)
    args = parser.parse_args()
    run(args.work.resolve(), args.previous_driver.resolve(), args.current_driver.resolve())
