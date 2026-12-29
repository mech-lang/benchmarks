"""Time the original FP32 row comprehension through the native array compiler."""
import argparse
import io
import json
import platform
import statistics
import struct
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import array_cpu
from cases import smoke_cases
from local import attention, relative_error, score
from portability import datasets
from qualify import inputs, fingerprint, unpack
from run import ROOT, check, digest, file_digest
from upstream import PROGRAMS, compile_reference

PROGRAM = "attention-f32"
SOURCE = ROOT / (PROGRAM + ".mec")


def execute(driver, tmp, n, d, payload, samples):
    width = n*d*4
    if len(payload) != 3*width:
        raise ValueError("incorrect input size")
    data = {k: dict(shape=[n,d], bytes=payload[i*width:(i+1)*width])
            for i,k in enumerate("QKV")}
    data["count"] = {"u64": n}
    meta, times, output = array_cpu.execute(driver, tmp, PROGRAM, data, samples)
    layout = meta["layout"]
    if (layout["schedule"] != "row-products" or layout["element"] != "f32"
            or layout["output_shape"] != [n,d]):
        raise ValueError("unexpected matrix pipeline")
    return dict(meta, case=f"{n}-{d}", kernel="attention",
                mode="array-aot", element="f32", shape=[n, d], cells=n*d,
                input_sha256=digest(payload), output_sha256=digest(output),
                samples_seconds=times), output


def run_case(driver, tmp, case, samples=0):
    n, d = case.inputs["Q"]["shape"]
    payload = b"".join(struct.pack(f"<{n*d}f", *case.inputs[k]["values"]) for k in "QKV")
    row, output = execute(driver, tmp, n, d, payload, samples)
    error = check(case, dict(row, status="ok", values=list(struct.unpack(f"<{n*d}f", output))),
                  max(1, samples), "array-aot", PROGRAM)
    row.update(status="passed", case=case.name, max_abs_error=error)
    return row


def archived_times(archive, row, samples):
    """Recheck every input and output byte before reusing a local reference."""
    if (not archive["full"] or archive["threads"] != 1 or archive["system"] != platform.platform()
            or archive["reference"] != "CFAL Futhark C"):
        raise ValueError("unmatched reference host")
    previous, = [r for r in archive["runs"] if r["case"] == row["case"]]
    if (previous["futhark_source_sha256"] != PROGRAMS["attention"][1]
            or previous["status"] != "passed" or previous["max_abs_error"] != 0
            or len(previous["futhark_c_samples_seconds"]) != samples
            or any(previous[k] != row[k] for k in ("shape", "element", "archive_input_sha256",
                                                    "input_sha256", "output_sha256"))):
        raise ValueError("unmatched archived reference")
    return previous["futhark_c_samples_seconds"]


def full_case(driver, tmp, exe, dataset, samples, archive=None):
    data = inputs(dataset, exe, tmp)
    n, d = data["Q"]["shape"]
    arrays = [Path(data[k]["file"]).read_bytes() for k in "QKV"]
    ones = struct.pack("<f", 1.) * (n*d)
    if n & (n-1) or any(buf != ones for buf in arrays):
        raise ValueError("expected the archived uniform inputs")
    row, output = execute(driver, tmp, n, d, b"".join(arrays), samples)
    if output != ones:
        raise ValueError("non-unit output for uniform attention")
    row["archive_input_sha256"] = fingerprint(data)
    if archive is not None:
        times = archived_times(archive, row, samples)
        row.update(status="passed", max_abs_error=0.)
        return row, times
    # Rebuild the binary inputs using the same FP32 payloads. Avoid decimal
    # conversion and keep both the input and output transport outside timing.
    packet = b"".join(b"b\x02"+bytes([len(axes)])+b" f32"+
                      struct.pack("<"+"q"*len(axes), *axes)+buf+b"\n"
                      for buf, axes in zip(arrays, [(n//d,d,d), (n,d), (n,d)]))
    timing = tmp / "reference.times"
    ref = subprocess.check_output([exe, "-e", f"main{d}", "-r", str(samples), "-t", timing, "-b"],
                                  input=packet, timeout=1200)
    stream = io.BytesIO(ref)
    unpack(stream, tmp / "ref.bin", "f32", [n//d,d,d], [n,d])
    if stream.read(1) or (tmp / "ref.bin").read_bytes() != output:
        raise ValueError("different reference output")
    times = [int(x)/1e6 for x in timing.read_text().splitlines()]
    row.update(status="passed", max_abs_error=0.)
    return row, times


def resume_full(report, saved, samples):
    """Resume only the same driver, hardware, sources and number of calls."""
    keys = ("system", "threads", "full", "source_sha256", "driver_sha256", "reference")
    if (not report["full"] or any(report[k] != saved[k] for k in keys)
            or report.get("reference_archive_sha256") != saved.get("reference_archive_sha256")):
        raise ValueError("cannot mix different configurations")
    cases = {row["dataset"] for row in datasets(True) if row["workload"] == "attention"}
    seen = set()
    for row in saved["runs"]:
        n, d = row["shape"]
        if (row["case"] != f"{n}-{d}" or row["case"] not in cases - seen
                or row["status"] != "passed" or row["max_abs_error"] != 0
                or row["futhark_source_sha256"] != PROGRAMS["attention"][1]
                or len(row["samples_seconds"]) != samples
                or len(row["futhark_c_samples_seconds"]) != samples):
            raise ValueError("invalid saved result")
        if (row["source_sha256"] != file_digest(SOURCE)
                or row["layout"]["schedule"] != "row-products"
                or row["layout"]["output_shape"] != [n,d]
                or "array" not in row["objects"]):
            raise ValueError("different program or schedule")
        seen.add(row["case"])
    report["resumed_utc"] = report["started_utc"]
    report["started_utc"] = saved["started_utc"]
    report["runs"] = saved["runs"].copy()
    return seen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--driver", required=True, type=Path)
    parser.add_argument("--cfal", required=True, type=Path)
    parser.add_argument("--samples", type=int, default=15)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--reuse-reference", type=Path,
                        help="use verified previous Futhark samples for full inputs on this host")
    parser.add_argument("--resume", action="store_true", help="reuse validated full cases from the output file")
    args = parser.parse_args()
    if args.samples < 2:
        parser.error("at least two samples required")
    report = dict(started_utc=datetime.now(timezone.utc).isoformat(), system=platform.platform(),
                  driver_sha256=file_digest(args.driver), threads=1, full=args.full, checks=[], runs=[],
                  source_sha256=file_digest(SOURCE), reference="CFAL Futhark C")
    archive = None
    if args.reuse_reference:
        if not args.full:
            parser.error("reference reuse requires full inputs")
        archive = json.loads(args.reuse_reference.read_text())
        report.update(reference_archive_sha256=file_digest(args.reuse_reference),
                      reference_archive_utc=archive["started_utc"])
    completed = resume_full(report, json.loads(args.output.read_text()), args.samples) if args.resume else set()
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        exe = compile_reference(args.cfal, "attention", tmp)
        for case in smoke_cases():
            if case.kernel == "attention":
                report["checks"].append(run_case(args.driver, tmp, case))
                print("checked", case.name, flush=True)
        plans = sorted([r for r in datasets(True) if r["workload"] == "attention"],
                       key=lambda r: int(r["n"])**2*int(r["d"])) if args.full else [None]
        for dataset in plans:
            if dataset and dataset["dataset"] in completed:
                continue
            if dataset:
                row, times = full_case(args.driver, tmp, exe, dataset, args.samples, archive)
            else:
                case, times = attention(exe, args.samples)
                row = run_case(args.driver, tmp, case, args.samples)
            actual = row["samples_seconds"]
            row.update(mean_seconds=statistics.mean(actual), median_seconds=statistics.median(actual),
                       relative_standard_error=relative_error(actual), futhark_source_sha256=PROGRAMS["attention"][1])
            report["runs"].append(score(row, times))
            args.output.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
            print(row["case"], row["mean_seconds"], row["futhark_relative_to_mech"], flush=True)


if __name__ == "__main__":
    main()
