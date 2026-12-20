"""Join every fixture and control, showing directional changes in both peers."""
import collections
import csv
import itertools
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
KEYS = ("level", "group", "case", "input_bytes", "policy")


def load(path):
    rows = {}
    with path.open() as f:
        for row in csv.DictReader(f):
            if row["group"] == "silesia":
                continue
            key = tuple(row.pop(k) for k in KEYS)
            if key in rows:
                raise ValueError(key)
            rows[key] = row
    if len(rows) != 328:
        raise ValueError(path)
    return rows


def totals(path):
    counts = collections.defaultdict(lambda: [0, 0, 0, 0])
    selected = False
    with (path.parent / "ledger.csv").open() as f:
        cases = iter([r for r in csv.DictReader(f) if r["policy"] == "reuse"])
    with path.open() as f:
        for line in f:
            fields = line.split()
            if fields[0] == "case":
                case = next(cases)
                if (case["level"], case["input_bytes"]) != tuple(fields[1:3]):
                    raise ValueError("raw order")
                selected = case["group"] != "silesia"
            elif fields[0] == "batch" and selected:
                role = int(fields[3])
                stat = counts[role]
                stat[0] += int(fields[4])
                stat[1] += int(fields[6])
                stat[2] += int(fields[7])
                stat[3] = max(stat[3], int(fields[8]) + 1)
    if next(cases, None) is not None or len(counts) != 4 or len({s[0] for s in counts.values()}) != 1:
        raise ValueError("incomplete raw timing")
    return counts


def main(dest, labels):
    baseline = HERE.parents[1] / "results"
    paths = {"default12": baseline / "m1-nativedefault12", "tuned12": baseline / "m1-native12"}
    paths.update({label: HERE / label / "m1" for label in labels})
    series = {name: load(path / "ledger.csv") for name, path in paths.items()}
    reference = series["tuned12"]
    if not all(s.keys() == reference.keys() for s in series.values()):
        raise ValueError("fixture inventory differs")
    dest.mkdir()
    with (dest / "all.csv").open("x") as f:
        w = None
        for key, before in reference.items():
            out = dict(zip(KEYS, key))
            for label, rows in series.items():
                out.update({label + "_" + k: v for k, v in rows[key].items()})
                if label in labels:
                    for field in ("mech_ns", "mech_cpu_ns", "c_ns", "c_cpu_ns"):
                        out[label + "_change_" + field] = float(rows[key][field]) - float(before[field])
            if w is None:
                w = csv.DictWriter(f, fieldnames=out.keys(), lineterminator="\n")
                w.writeheader()
            w.writerow(out)
    with (dest / "totals.csv").open("x") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["build", "policy", "codec", "calls", "elapsed_ns", "process_cpu_ns", "max_threads"])
        for name, path in paths.items():
            for role, counts in sorted(totals(path / "raw.txt").items()):
                w.writerow([name, ("reuse", "fresh")[role % 2], ("Mech", "C")[role // 2], *counts])
    for label, rows in series.items():
        windows = itertools.product(("6", "12"), ("reuse", "fresh"))
        values = [sum(row["pass"] == "True" for (l, group, _, _, p), row in rows.items()
                      if group == "fixtures" and (l, p) == window) for window in windows]
        selected = [k for k in reference if k[1] == "fixtures"]
        print(label, values, "slower Mech / C", *(sum(float(rows[k][x]) > float(reference[k][x])
              for k in selected) for x in ("mech_ns", "c_ns")))
        if label in labels:
            for k in selected:
                if rows[k]["pass"] != reference[k]["pass"]:
                    print(k[0], k[-1], k[2], rows[k]["pass"])


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2:])
