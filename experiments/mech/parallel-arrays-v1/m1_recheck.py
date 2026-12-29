"""Pair every MultiGrid class in both orders and reverse the original Attention run."""

import argparse
import json
import tempfile
from pathlib import Path

import attention_order_check as attention
from baseline_cpu import checked_time, metadata
from baseline_report import verify
from multigrid_order_check import measure
from run import digest, file_digest


def reverse_attention(work, driver, reference):
    exe = work / "attention/flash"
    if file_digest(exe) != reference["executable_sha256"] or file_digest(driver) != reference["driver_sha256"]:
        raise ValueError("different Attention build")
    for row in reference["runs"]:
        verify("attention", reference, row, "optimized")
        n, d = row["n"], row["d"]
        payload, _ = attention.inputs(n, d, False)
        with tempfile.TemporaryDirectory(dir=work) as directory:
            tmp = Path(directory)
            worker, meta = attention.compile_worker(tmp / "new", driver, row)
            mech, out = attention.mech_call(worker, meta, payload, n, d)
            neon, control = attention.neon_call(exe, tmp, None, n, d)
        if (digest(payload) != row["input_sha256"] or digest(out) != row["output_sha256"]
                or digest(control) != row["optimized_sha256"] or len(mech) != 2 or len(neon) != 2):
            raise ValueError("different Attention inputs, output or sample count")
        for sample in mech + neon:
            checked_time(sample)
        print("Attention", n, d, mech, neon, flush=True)
        yield dict(n=n, d=d, order=["mech", "optimized"], mech=mech, optimized=neon,
                   input_sha256=digest(payload), output_sha256=digest(out), optimized_sha256=digest(control),
                   max_abs_error=attention.compare_outputs(out, control))


def run(args):
    work = args.work.resolve()
    driver = args.mech / "target/release/examples/fused_qualification"
    data = metadata(args, 1)
    data.update(attention=[], multigrid=[])
    reports = {}
    for kernel, name in (("mg", "grid-mech"), ("attention", "attention")):
        report = json.loads((work / (name + ".json")).read_text())
        if any(data[k] != report[k] for k in ("system", "power", "cpu", "workers", "mech_revision", "cfal")):
            raise ValueError("mismatched compiler or hardware")
        for row in report["runs"]:
            verify(kernel, report, row, "optimized")
        reports[kernel] = report
    del data["runs"]

    def save():
        (work / "recheck.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")

    for row in reverse_attention(work, driver, reports["attention"]):
        data["attention"].append(row)
        save()
    # B was closest to parity. Give it the largest number of order pairs.
    for name, pairs in [("A", 4), ("B", 6), ("C", 2)]:
        for _ in range(pairs):
            rows = measure(work, work, head_to_head=name, pairs=1, vm_stat=True)
            data["multigrid"].extend(rows)
            save()
            print("MultiGrid", name, [r["seconds"] for r in rows], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", required=True, type=Path)
    parser.add_argument("--mech", required=True, type=Path)
    parser.set_defaults(kernel="recheck")
    run(parser.parse_args())
