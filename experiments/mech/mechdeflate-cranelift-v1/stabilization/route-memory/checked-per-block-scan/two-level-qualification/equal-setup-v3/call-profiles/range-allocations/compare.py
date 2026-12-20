"""Compare the two full fixture censuses. Each logical input must retain its output."""
import csv
import sys
from pathlib import Path


def read(path):
    with (path / "summary.csv").open() as f:
        rows = list(csv.DictReader(f))
    result = {(r["level"], r["case"]): r for r in rows}
    if len(result) != 162 or len(rows) != 162:
        raise ValueError("expected both levels and every fixture")
    return result


def compare(before, after, dest):
    a, b = read(before), read(after)
    if a.keys() != b.keys():
        raise ValueError("fixture inventory differs")
    with dest.open("x") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["level", "case", "allocations_before", "allocations_after",
                         "change", "bytes_before", "bytes_after", "byte_change"])
        for key, old in a.items():
            new = b[key]
            if old["mech_sha"] != new["mech_sha"]:
                raise ValueError(key)
            row = list(key)
            for k in ("allocations", "bytes"):
                x, y = int(old[k]), int(new[k])
                row.extend([x, y, y - x])
            writer.writerow(row)
            if row[4] or row[7]:
                print(*row)


if __name__ == "__main__":
    compare(*map(Path, sys.argv[1:]))
