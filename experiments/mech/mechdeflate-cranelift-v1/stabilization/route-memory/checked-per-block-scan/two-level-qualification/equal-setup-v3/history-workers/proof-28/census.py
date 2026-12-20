"""Count actual mapped allocations affected by a single threshold in prior tuned traces."""
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
TRACES = HERE.parents[1] / "call-profiles/range-allocations/after"


def main(page):
    with (TRACES / "summary.csv").open() as f:
        rows = list(csv.DictReader(f))
    if len({(r["level"], r["case"]) for r in rows}) != 162 or len(rows) != 162:
        raise ValueError("incomplete census")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["level", "case", "page_bytes", "allocations", "mappings", "mapped_bytes",
                     "changed_mappings", "changed_bytes"])
    for row in rows:
        path = TRACES / (row["level"] + "-" + row["case"] + ".txt")
        sizes = []
        changed = []
        count = 0
        for line in path.read_text().splitlines():
            if not line.startswith("alloc "):
                continue
            count += 1
            _, _, length, stride, size, alignment, zero, mapped = line.split()
            size = int(size)
            if size != int(length) * int(stride):
                raise ValueError(line)
            if mapped == "true":
                if zero != "true" or int(alignment) > page:
                    raise ValueError(line)
                sizes.append(size)
                if size < 64 * page:
                    changed.append(size)
        if count != int(row["allocations"]) or sum(sizes) != int(row["zero_mapped"]):
            raise ValueError(path)
        writer.writerow([row["level"], row["case"], page, count, len(sizes), sum(sizes),
                         len(changed), sum(changed)])


if __name__ == "__main__":
    main(int(sys.argv[1]))
