"""Join full v3 ledgers by case identity. Keep fresh and reused lifetimes separate."""
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "results/m1-baseline"
KEY = ("level", "group", "case", "input_bytes", "policy")
VALUES = ("mech_ns", "c_ns", "mech_cpu_ns", "c_cpu_ns", "mech_threads", "c_threads", "ratio", "pass")


def index(path):
    with (path / "ledger.csv").open() as f:
        rows = list(csv.DictReader(f))
    items = {tuple(row[k] for k in KEY): row for row in rows}
    if len(items) != len(rows) or len(items) != 376:
        raise ValueError(f"incomplete or duplicate case in {path}")
    return items


def totals(path):
    records = [[0] * 4 for _ in range(4)]
    for line in (path / "raw.txt").read_text().splitlines():
        fields = line.split()
        if fields[0] == "batch":
            role, n, _, wall, cpu, starts = map(int, fields[3:])
            for i, count in enumerate([n, wall, cpu, starts]):
                records[role][i] += count
    return records


def compare(tuned, out, default=None):
    inputs = {"baseline": BASE, "tuned": tuned}
    if default is not None:
        inputs["default"] = default
    data = {label: index(path) for label, path in inputs.items()}
    baseline = data["baseline"]
    if any(rows.keys() != baseline.keys() for rows in data.values()):
        raise ValueError("case or policy mismatch")
    out.mkdir()
    with (out / "comparison.csv").open("x") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([*KEY, *(f"{label}_{k}" for label in data for k in VALUES),
                    "mech_change_ns", "mech_ratio_to_baseline", "result"])
        for key, prior in baseline.items():
            current = data["tuned"][key]
            a, b = float(prior["mech_ns"]), float(current["mech_ns"])
            verdict = {("True", "False"): "regression", ("False", "True"): "gain",
                       ("False", "False"): "loss", ("True", "True"): "win"}
            w.writerow([*key, *(rows[key][k] for rows in data.values() for k in VALUES),
                        b - a, b / a, verdict[prior["pass"], current["pass"]]])
    with (out / "totals.csv").open("x") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["build", "actor", "policy", "calls", "elapsed_ns", "process_cpu_ns", "worker_starts"])
        for label, path in inputs.items():
            for role, values in enumerate(totals(path)):
                w.writerow([label, "mech" if role < 2 else "libdeflate",
                            "fresh" if role % 2 else "reuse", *values])


if __name__ == "__main__":
    compare(*map(Path, sys.argv[1:]))
