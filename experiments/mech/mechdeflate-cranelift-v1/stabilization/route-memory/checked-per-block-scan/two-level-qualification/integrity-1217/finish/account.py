"""Reconcile every development crossover row with its earlier audit counterpart."""
import csv
from collections import Counter
from pathlib import Path
from statistics import median
import sys


def read(path):
    with path.open(newline="") as stream:
        data = list(csv.DictReader(stream))
    def key(row):
        return tuple(row[k] for k in ("panel", "study", "level", "case", "input_bytes", "policy"))
    rows = {key(row): row for row in data}
    if len(rows) != len(data) or len(rows) != 619 * 2:
        raise ValueError(f"missing or duplicate rows in {path}")
    return rows


def save(path, rows):
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def reconcile(brief, measured, out):
    source, actual = read(brief/"comparisons.csv"), read(measured/"cases.csv")
    if set(actual) != set(source):
        raise ValueError("comparison identities differ")
    table = []
    for case, row in actual.items():
        old = source[case]
        for field in ("input_bytes", "input_sha256", "prefix_bytes", "prefix_sha256", "capacity"):
            if old[field] != row[field]:
                raise ValueError((field, case))
        if row["policy"] not in ("fresh", "reuse"):
            raise ValueError(case)
        a, b, orig = (float(x) for x in (row["A_ratio"], row["B_ratio"], old["ratio"]))
        flags = []
        for key, condition in (
            ("slower", b > 1), ("tied", b == 1),
            ("order split", row["B_order_split"] == "True"),
            ("visit split", row["B_visit_split"] == "True"),
            ("interval includes one", float(row["B_lower"]) <= 1 <= float(row["B_upper"])),
            ("slower than A", float(row["B_over_A"]) > 1),
            ("new loss vs A", a < 1 <= b), ("new loss vs audit", orig < 1 <= b),
        ):
            if condition:
                flags.append(key)
        table.append(dict(**row, audit_ratio=orig, audit_mech_first=old["mech_first"],
                          audit_c_first=old["c_first"], delta_ns=float(row["B_mech_ns"])-float(row["B_c_ns"]),
                          issues=" | ".join(flags)))
    out.mkdir()
    save(out/"ledger.csv", table)
    pending = [r for r in table if r["issues"]]
    if pending:
        save(out/"exceptions.csv", sorted(pending, key=lambda r: -r["delta_ns"]))
    def group(row):
        detail = row["input_bytes"] if row["study"] in ("size","contrast") else ""
        return tuple(row[k] for k in ("panel","level","study","policy")) + (detail,)
    summary = []
    for key in sorted(set(map(group, table))):
        items = [r for r in table if group(r)==key]
        n = len(items)
        counts = Counter(x for r in items for x in r["issues"].split(" | ") if x)
        def wins(field):
            return sum(float(r[field])<1 for r in items)
        def middle(field):
            return median(float(r[field]) for r in items)
        summary.append(dict(panel=key[0],level=key[1],study=key[2],lifetime=key[3],size=key[4],
                            cases=n,audit=wins("audit_ratio"),A=wins("A_ratio"),B=wins("B_ratio"),
                            mech_first=wins("B_mech_first"),c_first=wins("B_c_first"),
                            both=sum(max(float(r["B_mech_first"]),float(r["B_c_first"]))<1 for r in items),
                            upper_below=wins("B_upper"),ties=counts["tied"],splits=counts["order split"],
                            visits_split=counts["visit split"],uncertain=counts["interval includes one"],
                            slower_than_A=counts["slower than A"],lost_vs_A=counts["new loss vs A"],
                            lost_vs_audit=counts["new loss vs audit"],B_over_A=middle("B_over_A"),
                            C_over_C=middle("C_over_C"),B_over_C=middle("B_ratio"),
                            sum_B_over_C=sum(float(r["B_mech_ns"]) for r in items)/sum(float(r["B_c_ns"]) for r in items)))
    save(out/"groups.csv", summary)
    print("Crossover rows including panel overlaps", len(table), "flagged", len(pending))


if __name__ == "__main__":
    reconcile(*map(Path,sys.argv[1:]))
