"""Run additional CFAL implementations serially on the M1 with per-call VM checks."""
import argparse
import json
import math
import os
import re
import shutil
import struct
import subprocess
import tempfile
import time
from pathlib import Path

from baseline_cpu import checked_time, metadata, save
from multigrid_order_check import vm_counters
from run import ROOT, digest, file_digest

REF = ROOT / "results/apple-m1-full"
PAGE = os.sysconf("SC_PAGE_SIZE")


def run_one(cmd, folder, stdin=None, *, swap_limit_mib=1024):
    """Control wall time and system paging outside the program's inner timer."""
    before = vm_counters()
    start = time.monotonic()
    reason = None
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        with subprocess.Popen(cmd, cwd=folder, stdout=out, stderr=err, stdin=stdin) as proc:
            while proc.poll() is None:
                try:
                    proc.wait(timeout=1)
                    break
                except subprocess.TimeoutExpired:
                    if shutil.disk_usage(folder).free < 4 * 2**30:
                        reason = "less than 4 GiB disk free"
                    elif (vm_counters()["Swapouts"] - before["Swapouts"]) * PAGE > swap_limit_mib * 2**20:
                        reason = f"system swapouts exceeded {swap_limit_mib} MiB"
                    elif time.monotonic() - start > 600:
                        reason = "600 s limit"
                    if reason:
                        proc.kill()
                        break
        after = vm_counters()
        record = dict(vm_pages={k: after[k] - before[k] for k in before}, page_size=PAGE)
        out.seek(0)
        err.seek(0)
        log = err.read().decode()
        if reason:
            record.update(error=reason)
        elif proc.returncode:
            raise RuntimeError(f"exit {proc.returncode}: {log[-1300:]}")
        return record, out.read(), log


def result(record, buf, log, ref, kernel):
    if "error" in record:
        return
    t, = re.findall(r"^elapsed ([0-9.eE+-]+) s$", log, flags=re.M)
    record["seconds"] = checked_time(float(t))
    if kernel == "attention":
        if buf.strip() != b"errors 0":
            raise ValueError(f"unexpected attention output {buf[:150]!r}")
        matrix = struct.pack("<f", 1.) * (ref["n"] * ref["d"])
        if digest(matrix * 3) != ref["input_sha256"] or digest(matrix) != ref["output_sha256"]:
            raise ValueError("changed uniform attention input or output")
        record.update(errors=0, output_sha256=digest(matrix))
    else:
        residual = float(buf)
        if not math.isfinite(residual):
            raise ValueError("invalid residual")
        record.update(residual=residual, matched=math.isclose(residual, ref["optimized_residual"], rel_tol=1e-8))


def run(args):
    lang, kernel = args.kernel.split("-")
    reference = json.loads((REF / ("attention.json" if kernel == "attention" else "grid-mech.json")).read_text())
    expected = {r.get("dataset") or f"{r['n']}-{r['d']}" for r in reference["runs"]}
    if args.samples < 1 or len(set(args.cases)) != len(args.cases) or not set(args.cases) <= expected:
        raise ValueError("invalid cases or sample count")
    if kernel == "mg" and lang != "sac" and args.inputs is None:
        raise ValueError("grid input directory required")
    if args.kernel == "accelerate-mg" and not set(args.cases) <= {"A", "B"}:
        raise ValueError("Accelerate grid driver supports A and B")
    data = metadata(args, 1)
    if args.swap_limit_mib != 1024:
        data["swap_limit_mib"] = args.swap_limit_mib
    if lang == "accelerate":
        data["driver_sha256"] = file_digest(ROOT / "m1/Other.hs")
    if (data["system"].removesuffix("-Mach-O") != reference["system"].removesuffix("-Mach-O")
            or any(data[k] != reference[k] for k in ("cfal", "cpu", "power", "workers"))):
        raise ValueError("different host or source")
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "ACCELERATE_LLVM_NATIVE_THREADS"):
        os.environ[key] = "1"
    os.environ.update(OMP_DYNAMIC="FALSE", ACCELERATE_FLAGS="-fno-fast-math")
    for ref in reference["runs"]:
        name = ref.get("dataset") or f"{ref['n']}-{ref['d']}"
        if name not in args.cases:
            continue
        cmd = [args.binary]
        source = args.source
        if kernel == "attention":
            cmd += [str(ref["d"]), str(ref["n"])]
        elif lang == "sac":
            cmd = [args.binary.with_name("grid-" + name)]
            source = args.source.with_name("grid-" + name + ".sac")
        else:
            rhs = args.inputs / name / "rhs.bin"
            if file_digest(rhs) != ref["input_sha256"]:
                raise ValueError("different right-hand side")
            if lang == "dace":
                cmd += [ROOT / "m1/dace_mg.py", source.parent, str(ref["n"]), str(ref["steps"]), rhs]
            else:
                cmd += [name, rhs]
        if lang == "accelerate":
            cmd += ["+RTS", "-N1", "-RTS"]
        row = dict(dataset=name, n=ref["n"], input_sha256=ref["input_sha256"],
                   source_sha256=file_digest(source), executable_sha256=file_digest(cmd[0]),
                   calls=[])
        if lang == "dace":
            libs = (source.parent / ".dacecache").glob("*/build/libmg_dace*.dylib")
            row["graphs"] = {p.name: file_digest(p) for p in sorted(libs)}
            row["driver_sha256"] = file_digest(ROOT / "m1/dace_mg.py")
            if len(row["graphs"]) != 6:
                raise ValueError("expected six DaCe CPU graphs")
        data["runs"].append(row)
        for _ in range(args.samples):
            print("Running", args.kernel, name, flush=True)
            record, buf, log = run_one(cmd, args.work, swap_limit_mib=args.swap_limit_mib)
            result(record, buf, log, ref, kernel)
            row["calls"].append(record)
            save(args, data)
            print(name, record, flush=True)
            if "error" in record or not record.get("matched", True):
                break


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("mech", "work", "binary", "source", "inputs"):
        parser.add_argument("--" + option, type=lambda p: Path(p).absolute(), required=option != "inputs")
    parser.add_argument("--kernel", required=True, choices=(
        "accelerate-attention", "accelerate-mg", "sac-attention", "sac-mg", "dace-mg"))
    parser.add_argument("--samples", type=int, default=1)
    parser.add_argument("--swap-limit-mib", type=int, default=1024)
    parser.add_argument("--cases", nargs="+", required=True)
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    run(args)
