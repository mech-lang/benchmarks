"""Counterbalance worker order for the two smaller NAS MultiGrid classes."""

import argparse
import itertools
import json
import os
import subprocess
from pathlib import Path

from run import file_digest


def measure(previous, current):
    rows = []
    reports = {
        key: json.loads((root / "grid-mech.json").read_text())
        for key, root in (("previous", previous), ("current", current))
    }
    for index, case in enumerate(("A", "B")):
        info = reports["current"]["runs"][index]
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
        for order in itertools.permutations(("previous", "current", "nas")):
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
            rows.append(dict(dataset=case, order=order, seconds=times))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path)
    parser.add_argument("current", type=Path)
    args = parser.parse_args()
    print(json.dumps(measure(args.previous.resolve(), args.current.resolve()), indent=2))
