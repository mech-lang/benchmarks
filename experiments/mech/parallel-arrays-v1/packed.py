"""Time FP32 attention from Mech fixed-shape products and scalar row programs."""
import argparse
import io
import json
import math
import platform
import statistics
import struct
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from cases import smoke_cases
from local import attention, relative_error, score
from portability import datasets
from qualify import inputs, fingerprint, unpack
from run import ROOT, check, digest, file_digest
from upstream import PROGRAMS, compile_reference

TILES = ROOT / "attention-tiles"
ROWS = {"peak": ("fold", "best"), "weight": ("map", "peak"),
        "sum": ("fold", "total"), "normalize": ("map", "total")}


def product_source(k):
    # Specialize only the shared dimension of this valid 8 × 64 × 8 source.
    source = (TILES / "product.mec").read_text()
    if source.count(":8,64>") != 1 or source.count(":64,8>") != 1:
        raise ValueError("unexpected tile source")
    return source.replace(":8,64>", f":8,{k}>").replace(":64,8>", f":{k},8>")


def build(driver, tmp, n, d):
    if min(n, d) <= 0 or max(n, d) > 32768:
        raise ValueError("invalid panel extent")
    objects, evidence = [], {}
    def emit(name, src, *options):
        obj = tmp / (name + ".o")
        meta = json.loads(subprocess.check_output([driver, src, obj, *options]))
        if meta["profile"] != options[0] or meta["element"] != "f32":
            raise ValueError(f"unexpected backend for {src}")
        objects.extend(["-C", f"link-arg={obj}"])
        record = dict(source_sha256=file_digest(src), object_sha256=file_digest(obj), plan=meta)
        if platform.system() == "Darwin" and platform.machine() == "arm64":
            asm = subprocess.check_output(["otool", "-tv", obj], text=True)
            record["instructions"] = {op: asm.count(op) for op in ("fmla.4s", "fadd", "fdiv", "fcmp")}
        evidence[name] = record
        return meta

    for op, (profile, scalar) in ROWS.items():
        symbol = "mech_" + op
        meta = emit(op, TILES / (op+".mec"), profile, "item", symbol)
        if (meta["symbol"] != symbol or meta["varying"] != "item"
                or sorted(meta["inputs"]) != sorted([["item", 1], [scalar, 1]])):
            raise ValueError(f"wrong row ABI for {op}")
    for k in sorted({d, n}):
        src = tmp / f"product-{k}.mec"
        src.write_text(product_source(k))
        meta = emit(f"product-{k}", src, "product")
        if meta["tile"] != [8, k, 8] or meta["inputs"] != ["L", "R"]:
            raise ValueError("unmatched tiled product")
    (tmp / "products.rs").write_text(f"""const N: usize = {n};
const D: usize = {d};
unsafe extern "C" {{
    #[link_name = "mech_product_8_{d}_8"]
    fn scores(x: *const f32, y: *const f32, out: *mut f32);
    #[link_name = "mech_product_8_{n}_8"]
    fn weighted(x: *const f32, y: *const f32, out: *mut f32);
}}
""")
    (tmp / "worker.rs").write_bytes((TILES / "worker.rs").read_bytes())
    worker = tmp / "worker"
    subprocess.run(["rustc", "--edition=2024", "-C", "opt-level=3", *objects, tmp / "worker.rs",
                    "-o", worker], check=True)
    return worker, evidence


def execute(driver, tmp, n, d, payload, samples):
    if len(payload) != 12*n*d:
        raise ValueError("incorrect input size")
    worker, evidence = build(driver, tmp, n, d)
    result = subprocess.check_output([worker, str(samples)], input=payload, timeout=900)
    times = list(struct.unpack_from(f"<{samples}d", result))
    if any(t <= 0 or not math.isfinite(t) for t in times) or len(result) != 8*samples + 4*n*d:
        raise ValueError("invalid worker timing or geometry")
    output = result[8*samples:]
    return dict(program="attention-tiles", case=f"{n}-{d}", kernel="attention",
                mode="packed-warm", element="f32", shape=[n, d], cells=n*d,
                input_sha256=digest(payload), output_sha256=digest(output),
                worker_sha256=file_digest(worker), kernels=evidence, samples_seconds=times), output


def run_case(driver, tmp, case, samples=0):
    n, d = case.inputs["Q"]["shape"]
    payload = b"".join(struct.pack(f"<{n*d}f", *case.inputs[k]["values"]) for k in "QKV")
    row, output = execute(driver, tmp, n, d, payload, samples)
    error = check(case, dict(row, status="ok", values=list(struct.unpack(f"<{n*d}f", output))),
                  samples, "packed-warm", "attention-f32")
    row.update(status="passed", case=case.name, max_abs_error=error)
    return row


def full_case(driver, tmp, exe, dataset, samples):
    data = inputs(dataset, exe, tmp)
    n, d = data["Q"]["shape"]
    arrays = [Path(data[k]["file"]).read_bytes() for k in "QKV"]
    ones = struct.pack("<f", 1.) * (n*d)
    if n & (n-1) or any(buf != ones for buf in arrays):
        raise ValueError("expected the archived uniform inputs")
    row, output = execute(driver, tmp, n, d, b"".join(arrays), samples)
    if output != ones:
        raise ValueError("non-unit output for uniform attention")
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
    row.update(status="passed", max_abs_error=0., archive_input_sha256=fingerprint(data))
    return row, times


def resume_full(report, saved, samples):
    """Resume only the same driver, hardware, sources and number of calls."""
    keys = ("system", "threads", "full", "schedule_sha256", "driver_sha256", "reference")
    if not report["full"] or any(report[k] != saved[k] for k in keys):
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
        for depth in (n,d):
            if row["kernels"][f"product-{depth}"]["source_sha256"] != digest(product_source(depth).encode()):
                raise ValueError("product source changed")
        for op in ROWS:
            if row["kernels"][op]["source_sha256"] != file_digest(TILES / (op+".mec")):
                raise ValueError("row source changed")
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
    parser.add_argument("--resume", action="store_true", help="reuse validated full cases from the output file")
    args = parser.parse_args()
    if args.samples < 2:
        parser.error("at least two samples required")
    report = dict(started_utc=datetime.now(timezone.utc).isoformat(), system=platform.platform(),
                  driver_sha256=file_digest(args.driver), threads=1, full=args.full, checks=[], runs=[],
                  schedule_sha256=file_digest(TILES / "worker.rs"), reference="CFAL Futhark C")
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
                row, times = full_case(args.driver, tmp, exe, dataset, args.samples)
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
