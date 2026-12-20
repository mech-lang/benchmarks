"""Report both peers' changes since 17, separately for each configuration."""
import csv
from pathlib import Path
import sys

KEY = ("level", "group", "case", "input_bytes", "policy")
TIMES = ("mech_ns", "c_ns", "mech_cpu_ns", "c_cpu_ns")
RESULTS = Path(__file__).resolve().parents[2] / "results"


def read(tag):
    with (RESULTS / ("m1-native" + tag) / "ledger.csv").open() as f:
        rows = list(csv.DictReader(f))
    ledger = {tuple(row.pop(k) for k in KEY): row for row in rows}
    if len(rows) != 376 or len(ledger) != len(rows):
        raise ValueError("missing or duplicate rows")
    return ledger


def compare(dest, prefix):
    before, after = read(prefix + "17"), read(prefix + "28")
    if before.keys() != after.keys():
        raise ValueError("inventory differs")
    differences = {}
    name = prefix or "tuned"
    with (dest / (name + "-changes.csv")).open("x") as f:
        writer = None
        for k, current in after.items():
            row = dict(zip(KEY, k))
            for tag, source in (("previous_", before[k]), ("current_", current)):
                row.update({tag + field: number for field, number in source.items()})
            delta = {t: float(current[t]) - float(before[k][t]) for t in TIMES}
            differences[k] = delta
            row.update({"change_" + t: change for t, change in delta.items()})
            if writer is None:
                writer = csv.DictWriter(f, fieldnames=list(row), lineterminator="\n")
                writer.writeheader()
            writer.writerow(row)
    for group in ("fixtures", "silesia"):
        items = [k for k in after if k[1] == group]
        slower = [sum(differences[k][t] > 0 for k in items) for t in TIMES[:2]]
        flips = sum(before[k]["pass"] != after[k]["pass"] for k in items)
        print(name, group, len(items), "slower Mech and C", *slower, "changed outcomes", flips)
    return {(k[0], k[2], k[-1]): d for k, d in differences.items() if k[1] == "silesia"}


def report(dest):
    with (dest / "silesia-deltas.md").open("x") as f:
        print("# Silesia elapsed time changes from build 17 to 28\n", file=f)
        print("Each cell is the change in median milliseconds for **Mech / libdeflate**. "
              "Positive numbers mean slower. The comparison uses the same configuration "
              "and setup for both builds. [Absolute times](README.md) include process CPU "
              "and maximum thread counts. The [scorecard](changes.md) lists every loss.\n", file=f)
        for prefix, name in (("", "Tuned"), ("default", "Default")):
            rows = compare(dest, prefix)
            cases = list(dict.fromkeys(k[1] for k in rows))
            if len(rows) != 48 or len(cases) != 12:
                raise ValueError("missing Silesia file")
            print("## " + name + "\n", file=f)
            print(f"[Every pair, including fixtures and controls]({prefix or 'tuned'}-changes.csv)\n", file=f)
            print("| File | Level 6 reuse | Level 6 fresh | Level 12 reuse | Level 12 fresh |", file=f)
            print("|---|---:|---:|---:|---:|", file=f)
            for case in cases:
                cells = []
                for level in ("6", "12"):
                    for policy in ("reuse", "fresh"):
                        item = rows[level, case, policy]
                        cells.append(" / ".join(f"{item[t]/1e6:+.3f}" for t in TIMES[:2]))
                print("| " + " | ".join([case, *cells]) + " |", file=f)
            if not prefix:
                print(file=f)


if __name__ == "__main__":
    report(Path(sys.argv[1]))
