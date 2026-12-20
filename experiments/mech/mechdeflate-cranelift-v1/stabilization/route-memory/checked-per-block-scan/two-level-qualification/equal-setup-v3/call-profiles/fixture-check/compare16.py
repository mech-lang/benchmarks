"""Compare all fixture and control rows against both candidate 16 builds."""
import csv
import itertools
from pathlib import Path
import sys

from compare import HERE, KEYS, load, totals


def compare(dest, labels):
    full = HERE.parents[1] / "results"
    paths = {"default16": full / "m1-nativedefault16", "tuned16": full / "m1-native16"}
    paths.update({label: HERE / label / "m1" for label in labels})
    series = {name: load(path / "ledger.csv") for name, path in paths.items()}
    original = series["tuned16"]
    if not all(rows.keys() == original.keys() for rows in series.values()):
        raise ValueError("fixture inventory differs")
    dest.mkdir()
    with (dest / "all.csv").open("x") as f:
        writer = None
        for key, previous in original.items():
            out = dict(zip(KEYS, key))
            for name, rows in series.items():
                out.update({name + "_" + k: value for k, value in rows[key].items()})
                if name in labels:
                    for field in ("mech_ns", "mech_cpu_ns", "c_ns", "c_cpu_ns"):
                        out[name + "_change_" + field] = float(rows[key][field]) - float(previous[field])
            if writer is None:
                writer = csv.DictWriter(f, fieldnames=list(out), lineterminator="\n")
                writer.writeheader()
            writer.writerow(out)
    with (dest / "totals.csv").open("x") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["build", "policy", "codec", "calls", "elapsed_ns", "process_cpu_ns", "max_threads"])
        for name, path in paths.items():
            for role, counts in sorted(totals(path / "raw.txt").items()):
                writer.writerow([name, ("reuse", "fresh")[role % 2], ("Mech", "C")[role // 2], *counts])
    panel = [key for key in original if key[1] == "fixtures"]
    for name, rows in series.items():
        wins = [sum(rows[k]["pass"] == "True" for k in panel if (k[0], k[-1]) == pair)
                for pair in itertools.product(("6", "12"), ("reuse", "fresh"))]
        slower = [sum(float(rows[k][x]) > float(original[k][x]) for k in panel)
                  for x in ("mech_ns", "c_ns")]
        print(name, wins, "slower Mech / C", *slower)
        if name in labels:
            for k in panel:
                if rows[k]["pass"] != original[k]["pass"]:
                    print(k[0], k[-1], k[2], rows[k]["pass"])


if __name__ == "__main__":
    compare(Path(sys.argv[1]), sys.argv[2:])
