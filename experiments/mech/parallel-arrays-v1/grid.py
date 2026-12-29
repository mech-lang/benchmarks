"""Run the compact periodic stencil with the study's FP64 binary grid inputs."""
import argparse
import json
import math
import platform
import runpy
import shutil
import statistics
import struct
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from compact import emit
from local import relative_error, score
from portability import datasets
from qualify import inputs, fingerprint
from run import ROOT, file_digest
from upstream import PROGRAMS, compile_reference

SOURCE = ROOT / "multigrid-periodic.mec"


def check_layout(meta):
    def kind(floating):
        return dict(float=floating, scalar_bytes=8, signed=False)

    def name(port):
        return bytes.fromhex(port["name"].removeprefix("mech-source-input-")).decode()

    array, side, steps = meta["inputs"]
    out, = meta["output_types"]
    if (meta["input_words"] != 8 or meta["output_words"] != 1 or out["kind"] != kind(True)
            or [(name(p), p["input_offset"], p["type"]["words"]) for p in meta["inputs"]]
            != [("B", 0, 6), ("size", 6, 1), ("iterations", 7, 1)]
            or any(p["type"]["kind"] != kind(False) for p in (side, steps))
            or array["type"]["kind"]["array_element"]["kind"] != kind(True)):
        raise ValueError("unrecognized grid ABI")


def build(api, driver, tmp, data):
    config = tmp / "inputs.json"
    config.write_text(json.dumps(data))
    obj = tmp / "entry.o"
    meta = emit(driver, SOURCE, config, obj, False)
    restored = emit(driver, SOURCE, config, tmp / "decoded.o", True)
    for layout in (meta, restored):
        check_layout(layout)
    if meta["object_sha256"] != restored["object_sha256"]:
        raise ValueError("decoded grid artifact changed code")
    shutil.copyfile(ROOT / "grid_worker.rs", tmp / "main.rs")
    shutil.copytree(api["RUNTIME"], tmp / "compact_runtime")
    cmd = ["rustc", "--edition=2024", "-C", "opt-level=3", "-C", "panic=abort",
           "-C", "link-arg=entry.o", "main.rs", "-o", "worker"]
    subprocess.run(api["compact_runtime_link"](cmd, obj), cwd=tmp, check=True)
    return tmp / "worker", meta


def measure(exe, worker, data, samples):
    n, steps = data["size"]["u64"], data["iterations"]["u64"]
    if data["B"]["shape"] != [1, n**3] or data["B"]["packed_le"] != "f64":
        raise ValueError("unexpected FP64 grid")
    grid = Path(data["B"]["file"])
    if grid.stat().st_size != 8*n**3:
        raise ValueError("input is truncated")
    with grid.open("rb") as source:
        measured = subprocess.check_output([worker, str(n), str(steps), str(samples)],
                                           stdin=source, timeout=1800, text=True)
    calls = [line.split() for line in measured.splitlines()]
    if [int(row[0]) for row in calls] != list(range(samples+1)):
        raise ValueError("missing warmup or timed call")
    # Use mgNAS, the entry named in the study's MG/futhark/job.sh.
    packet = grid.with_suffix(".bin")
    with packet.open("wb") as f, grid.open("rb") as source:
        f.write(b"b\x02\x00 i64" + struct.pack("<q", steps))
        f.write(b"\nb\x02\x03 f64" + struct.pack("<qqq", n, n, n))
        shutil.copyfileobj(source, f)
    times = grid.with_suffix(".times")
    with packet.open("rb") as f:
        result = subprocess.check_output([exe, "-e", "mgNAS", "-t", times, "-r", str(samples)],
                                         stdin=f, text=True, timeout=1800)
    ref = float(result.strip().removesuffix("f64"))
    values = [float(row[2]) for row in calls]
    if not math.isfinite(ref) or any(v != values[0] or not math.isclose(
            ref, v, rel_tol=1e-12, abs_tol=1e-12) for v in values):
        raise ValueError(f"unstable or incorrect residual {values}, expected {ref}")
    seconds = [float(row[1]) for row in calls[1:]]
    if any(t <= 0 or not math.isfinite(t) for t in seconds):
        raise ValueError("invalid grid timing")
    item = dict(program=SOURCE.stem, kernel="multigrid", mode="compact-warm",
                case=f"{n}x{steps}", input_sha256=fingerprint(data), status="passed",
                reference="CFAL Futhark C mgNAS", futhark_source_sha256=PROGRAMS["multigrid"][1],
                output=values[0], expected=ref, max_abs_error=abs(values[0]-ref),
                peak_payload_bytes=max(int(row[3]) for row in calls),
                samples_seconds=seconds, mean_seconds=statistics.mean(seconds),
                relative_standard_error=relative_error(seconds))
    return score(item, [int(t)/1e6 for t in times.read_text().splitlines()])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--driver", required=True, type=Path)
    parser.add_argument("--mech", required=True, type=Path)
    parser.add_argument("--cfal", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--samples", default=2, type=int)
    parser.add_argument("classes", choices=["A","B","C"], nargs="+")
    args = parser.parse_args()
    if args.samples < 2 or not __debug__:
        parser.error("at least two samples and Python assertions required")
    api = runpy.run_path(str(args.mech.resolve() / "scripts/qualify-polybench-compact-call.py"))
    report = dict(started_utc=datetime.now(timezone.utc).isoformat(), system=platform.platform(),
                  driver_sha256=file_digest(args.driver), source_sha256=file_digest(SOURCE),
                  threads=1, runs=[])
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        exe = compile_reference(args.cfal, "multigrid", tmp)
        for dataset in datasets(True):
            if dataset["workload"] != "mg" or dataset["dataset"] not in args.classes:
                continue
            build_dir = tmp / dataset["dataset"]
            build_dir.mkdir()
            data = inputs(dataset, exe, build_dir)
            worker, meta = build(api, args.driver, build_dir, data)
            row = measure(exe, worker, data, args.samples)
            row.update(dataset=dataset["dataset"], worker_sha256=file_digest(worker),
                       object_sha256=meta["object_sha256"], decoded_identical=True)
            report["runs"].append(row)
            args.output.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
            print(row["dataset"], row["mean_seconds"], row["futhark_relative_to_mech"], flush=True)


if __name__ == "__main__":
    main()
