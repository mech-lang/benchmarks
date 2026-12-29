"""Time the OpenMP problem with one CPU worker and check the archived full outputs."""
import argparse
import json
import math
import struct
import tempfile
from pathlib import Path

import array_cpu
from baseline_cpu import checked_time, metadata, run_c, save
from baseline_report import verify
from nbody_report import STUDY
from run import ROOT, digest, file_digest

ORDERED = ROOT / "results/apple-m1-ordered-scans/nbody.json"


def run(args):
    driver = args.mech / "target/release/examples/fused_qualification"
    archive = json.loads(ORDERED.read_text())
    report = metadata(args, 1)
    if (file_digest(driver) != archive["driver_sha256"] or
            file_digest(args.openmp) != archive["builds"]["optimized"]["executable_sha256"]
            or any(report[k] != archive[k] for k in ("cpu", "system", "power", "cfal", "mech_revision"))):
        raise ValueError("use the matched Mech build, machine and OpenMP binary")
    report.update(driver_sha256=file_digest(driver), executable_sha256=file_digest(args.openmp),
                  mech_source_sha256=file_digest(ROOT / "nbody-openmp.mec"),
                  ordered_reference_sha256=file_digest(ORDERED))
    for row, (n, steps) in zip(archive["runs"], STUDY.items(), strict=True):
        if verify("nbody", archive, row, "strict") != "exact" or (row["n"], row["steps"]) != (n, steps):
            raise ValueError("missing ordered reference")
        case = dict(P=dict(shape=[n, 3], values=[float(i * j) for i in range(n) for j in (1, 2, 3)]),
                    M=dict(shape=[n, 1], values=[1.0] * n), delta=0.01,
                    count=dict(u64=n), iterations=dict(u64=steps))
        if digest(json.dumps(case, sort_keys=True).encode()) != row["input_sha256"]:
            raise ValueError("different initial conditions")
        item = dict(n=n, steps=steps, input_sha256=row["input_sha256"], calls=[])
        report["runs"].append(item)
        with tempfile.TemporaryDirectory(dir=args.work) as folder:
            tmp = Path(folder)
            for name in ("mech", "optimized"):
                if name == "mech":
                    meta, (seconds,), buf = array_cpu.execute(driver, tmp, "nbody-openmp", case, 0, 1)
                    item["objects"] = meta["objects"]
                    if meta["layout"]["schedule"] != "stream-reduce":
                        raise ValueError("different schedule")
                else:
                    out, _ = run_c(args, args.openmp, [n, steps, 1], 1, tmp)
                    seconds = float(out)
                    buf = (tmp / "positions.bin").read_bytes()
                if len(buf) != n * 24 or not all(math.isfinite(x) for x, in struct.iter_unpack("<d", buf)):
                    raise ValueError("invalid positions")
                sha = digest(buf)
                if sha != row[name + "_sha256"]:
                    raise ValueError(f"{name} output differs between worker counts")
                item["calls"].append(dict(program=name, seconds=checked_time(seconds), output_sha256=sha))
                print(n, name, seconds, sha[:10], flush=True)
                save(args, report)


def strict(args):
    archive = json.loads(ORDERED.read_text())
    fast = json.loads((args.work / "nbody-1c.json").read_text())
    report = metadata(args, 1)
    binary = file_digest(args.openmp)
    if (binary != archive["builds"]["strict"]["executable_sha256"]
            or fast["ordered_reference_sha256"] != file_digest(ORDERED)
            or any(report[k] != fast[k] for k in ("cpu", "system", "power", "workers", "cfal", "mech_revision"))):
        raise ValueError("use the matched strict executable, machine and archive")
    report.update(executable_sha256=binary, ordered_reference_sha256=file_digest(ORDERED))
    for ref, row, (n, steps) in zip(archive["runs"], fast["runs"], STUDY.items(), strict=True):
        if (verify("nbody", archive, ref, "strict") != "exact" or (ref["n"], ref["steps"]) != (n, steps)
                or row["input_sha256"] != ref["input_sha256"]):
            raise ValueError("different strict problem")
        with tempfile.TemporaryDirectory(dir=args.work) as folder:
            out, _ = run_c(args, args.openmp, [n, steps, 1], 1, Path(folder))
            sha = file_digest(Path(folder) / "positions.bin")
        if sha != row["calls"][0]["output_sha256"] or sha != ref["strict_sha256"]:
            raise ValueError("ordered result changed")
        report["runs"].append(dict(n=n, steps=steps, input_sha256=ref["input_sha256"],
                                   seconds=checked_time(float(out)), output_sha256=sha))
        save(args, report)
        print(n, "strict", out.strip(), sha[:10], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("work", "mech", "openmp"):
        parser.add_argument("--" + arg, type=lambda p: Path(p).resolve(), required=True)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    args.kernel = "nbody-strict-1c" if args.strict else "nbody-1c"
    (strict if args.strict else run)(args)
