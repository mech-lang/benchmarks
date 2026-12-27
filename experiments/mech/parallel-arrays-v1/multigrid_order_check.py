"""Counterbalance worker order for NAS MultiGrid using fresh processes."""

import argparse
import itertools
import json
import math
import os
import subprocess
from pathlib import Path

from run import file_digest


def vm_counters():
    """Read system-wide macOS page counts outside the worker process."""
    keys = ("Compressions", "Decompressions", "Swapins", "Swapouts")
    lines = subprocess.check_output(["vm_stat"], text=True).splitlines()
    counts = {}
    for line in lines:
        key, _, value = line.partition(":")
        if key in keys:
            counts[key] = int(value.strip().rstrip("."))
    if set(counts) != set(keys):
        raise ValueError("missing vm_stat page counters")
    return counts


def measure(
    previous, current, *, pair_c=False, c_pairs=1, head_to_head=None, pairs=1,
    three_way=None, vm_stat=False,
):
    if head_to_head is not None and three_way is not None:
        raise ValueError("select only one single-class comparison")
    selected = head_to_head if head_to_head is not None else three_way
    if selected is not None and (selected not in ("A", "B", "C") or pair_c):
        raise ValueError("select either a single class or the full comparison")
    if pairs < 1 or (head_to_head is None and pairs != 1):
        raise ValueError("repeating a single class requires --head-to-head and a positive pair count")
    if c_pairs < 1 or (not pair_c and c_pairs != 1):
        raise ValueError("repeating C requires --pair-c and a positive number of order pairs")
    rows = []
    reports = {
        key: json.loads((root / "grid-mech.json").read_text())
        for key, root in (("previous", previous), ("current", current))
    }
    cases = selected or ("ABC" if pair_c else "AB")
    for case in cases:
        index = "ABC".index(case)
        info = reports["current"]["runs"][index]
        if info["dataset"] != case or reports["previous"]["runs"][index]["dataset"] != case:
            raise ValueError(f"unexpected dataset order for {case}")
        folder = current / "multigrid" / case
        rhs = folder / "rhs.bin"
        nas = current / "multigrid" / "fortran" / "bin" / f"mg.{case}.x"
        workers = {
            "previous": previous / "multigrid" / case / "worker",
            "current": folder / "worker",
        }
        if file_digest(rhs) != info["input_sha256"] or file_digest(nas) != info["executable_sha256"]:
            raise ValueError(f"inputs or reference build changed for {case}")
        for key, exe in workers.items():
            old = reports[key]["runs"][index]
            if old["input_sha256"] != info["input_sha256"]:
                raise ValueError("unmatched inputs")
            if file_digest(exe) != old["build"]["worker_sha256"]:
                raise ValueError(f"unexpected {key} worker")
        # The default C comparison skips the old compiler to keep the run short.
        if head_to_head or (case == "C" and not three_way):
            names = ("current", "nas")
            repeats = pairs if head_to_head else c_pairs
        else:
            names = ("previous", "current", "nas")
            repeats = 1
        for order in list(itertools.permutations(names)) * repeats:
            times = {}
            pages = {}
            for name in order:
                if vm_stat:
                    before = vm_counters()
                if name == "nas":
                    text = subprocess.check_output(
                        [nas], cwd=folder, text=True,
                        env=dict(os.environ, OMP_NUM_THREADS="1", OMP_DYNAMIC="FALSE"),
                    )
                    (record,) = [line for line in text.splitlines() if "CFAL_TIME" in line]
                    _, seconds, residual = record.split()
                    if "VERIFICATION SUCCESSFUL" not in text or float(residual) != info["optimized_residual"]:
                        raise ValueError("NAS verification failed")
                else:
                    with rhs.open("rb") as stream:
                        text = subprocess.check_output(
                            [workers[name], str(info["n"]), str(info["steps"]), "1"], stdin=stream
                        )
                    _, seconds, residual, _ = text.split()
                    if float(residual).hex() != info["mech_residual"].hex():
                        raise ValueError(f"changed residual for {case}")
                if vm_stat:
                    after = vm_counters()
                    pages[name] = {k: after[k] - v for k, v in before.items()}
                times[name] = float(seconds)
                if not math.isfinite(times[name]) or times[name] <= 0:
                    raise ValueError(f"invalid {name} time on {case}")
            row = dict(dataset=case, order=order, seconds=times)
            if vm_stat:
                row.update(page_size=os.sysconf("SC_PAGE_SIZE"), vm_pages=pages)
            rows.append(row)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path)
    parser.add_argument("current", type=Path)
    parser.add_argument(
        "--pair-c", action="store_true", help="also run current Mech and NAS in both orders on C"
    )
    parser.add_argument(
        "--c-pairs", type=int, default=1, help="repeat both run orders this many times with --pair-c"
    )
    parser.add_argument(
        "--head-to-head", choices=list("ABC"), help="compare just current Mech and NAS on one class"
    )
    parser.add_argument(
        "--pairs", type=int, default=1, help="times to run both orders with --head-to-head"
    )
    parser.add_argument(
        "--three-way", choices=list("ABC"), help="run all six orders of previous Mech, current Mech and NAS"
    )
    parser.add_argument(
        "--vm-stat", action="store_true", help="record macOS page counter deltas around each process"
    )
    args = parser.parse_args()
    rows = measure(
        args.previous.resolve(), args.current.resolve(), pair_c=args.pair_c, c_pairs=args.c_pairs,
        head_to_head=args.head_to_head, pairs=args.pairs, three_way=args.three_way, vm_stat=args.vm_stat,
    )
    print(json.dumps(rows, indent=2))
