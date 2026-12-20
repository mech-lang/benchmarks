"""Keep each machine symbol distinct, including newly retained fallback bodies."""
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from compare_phases import read, summary


def emit(original, changed, target):
    before, after = map(read, [original, changed])
    writer = csv.writer(target, lineterminator="\n")
    writer.writerow(["symbol", "presence", *(
        f"{build}_{metric}" for build in ("before", "after")
        for metric in ("instructions", "comparisons", "conditional_branches", "stack_operations")
    )])
    for name in sorted(before.keys() | after.keys()):
        presence = "both" if name in before and name in after else "added" if name in after else "removed"
        writer.writerow([name, presence, *summary(before.get(name, [])), *summary(after.get(name, []))])


if __name__ == "__main__":
    emit(*map(Path, sys.argv[1:]), sys.stdout)
