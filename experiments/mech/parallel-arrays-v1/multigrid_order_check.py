"""Counterbalance worker order for NAS MultiGrid using fresh processes."""

import argparse
import itertools
import json
import math
import os
import subprocess
from pathlib import Path

from run import file_digest


def measure(previous, current, *, pair_c=False, c_pairs=1, head_to_head=None, pairs=1):
    if head_to_head is not None and (head_to_head not in ("A", "B", "C") or pair_c):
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
    cases = head_to_head or ("ABC" if pair_c else "AB")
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
        # Keep Class C and single-class comparisons to the two contenders.
        # The standard A and B runs also evaluate the previous compiler.
        if head_to_head or case == "C":
            names = ("current", "nas")
            repeats = pairs if head_to_head else c_pairs
        else:
            names = ("previous", "current", "nas")
            repeats = 1
        for order in list(itertools.permutations(names)) * repeats:
            times = {}
            for name in order:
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
                times[name] = float(seconds)
                if not math.isfinite(times[name]) or times[name] <= 0:
                    raise ValueError(f"invalid {name} time on {case}")
            rows.append(dict(dataset=case, order=order, seconds=times))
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
    args = parser.parse_args()
    rows = measure(
        args.previous.resolve(), args.current.resolve(), pair_c=args.pair_c, c_pairs=args.c_pairs,
        head_to_head=args.head_to_head, pairs=args.pairs,
    )
    print(json.dumps(rows, indent=2))
