"""Compare the existing header with and without a keyed meter for the closed trace."""
from collections import defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "order-28"))
import order

order.BUILDS = ("28", "30", "default28", "default30")


def replay(folder, output):
    sums = defaultdict(lambda: [0, 0, 0, 0])
    rows, batches = [], []
    for name in order.BUILDS:
        for direction in order.ORDERS:
            with (folder / f"{name}-{direction}.txt").open() as stream:
                rows.extend(order.read(stream, order.records(direction),
                                       name, direction, sums, batches))
    order.q.require(len(rows) == 256 and len(batches) == 6144, "incomplete run")
    output.mkdir()
    order.write(output / "cases.csv", rows)
    order.write(output / "batches.csv", batches)
    order.write(output / "totals.csv", [dict(build=b, order=o, policy=p, actor=a, calls=n,
                                             elapsed_ns=w, cpu_ns=c, max_threads=t)
                                       for (b, o, p, a), (n, w, c, t) in sums.items()])
    keys = ("order", "position", "level", "case", "policy")
    indexed = {(r["build"], tuple(r[k] for k in keys)): r for r in rows}
    order.q.require(len(indexed) == 256, "duplicate result")
    changes = []
    for (name, key), row in indexed.items():
        if name.endswith("30"):
            old = indexed[(name[:-2] + "28", key)]
            change = dict(zip(keys, key), configuration="default" if name.startswith("default") else "tuned")
            for k in ("mech_ns", "mech_cpu_ns", "c_ns", "c_cpu_ns", "ratio"):
                change[k] = row[k] - old[k]
            changes.append(change)
    order.write(output / "changes.csv", changes)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    {"collect": order.collect, "replay": replay}[action](*map(Path, args))
