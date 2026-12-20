"""Produce the M1 fixture comparison from replayed rows, preserving both orders."""
from pathlib import Path
import csv

HERE = Path(__file__).resolve().parent
builds = ("28", "check31", "check31-pair", "default28")
orders = ("published", "reverse")
columns = (("6", "reuse"), ("6", "fresh"), ("12", "reuse"), ("12", "fresh"))


def load(name):
    with (HERE / "results" / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


def one(rows, **attrs):
    row, = (r for r in rows if all(r[k] == v for k, v in attrs.items()))
    return row


def table(header, data):
    print("| " + " | ".join(header) + " |")
    print("|---|" + "---:|" * (len(header) - 1))
    for row in data:
        assert len(row) == len(header)
        print("| " + " | ".join(map(str, row)) + " |")


def main():
    data, totals, counts, changes = map(load, ["cases", "totals", "counts", "changes"])
    assert len(data) == 2624 and len(changes) == 1968
    print("# Matched fixture results on Apple M1\n")
    print("Each cell gives v3 wins / wins under both v3 and the paired audit, out of 81. "
          "The two alternating controls per policy are preserved separately. "
          "The [full rows](results/cases.csv) include elapsed time, process CPU, threads, ratios and round counts. "
          "See the [timing plan](PLAN.md) and [raw logs](raw/).\n")
    rows = []
    for order in orders:
        for build in builds:
            values = []
            for level, policy in columns:
                row = one(counts, build=build, order=order, level=level, policy=policy)
                values.append(row["v3"] + " / " + row["both"])
            rows.append([build, order, *values])
    table(["Build", "Order", "L6 reuse", "L6 fresh", "L12 reuse", "L12 fresh"], rows)

    print("\n## Regressions\n")
    print("All 324 fixture comparisons in each order count. Changes in controls are included "
          "in the [complete deltas](results/changes.csv). A positive time change means slower.\n")
    rows = []
    for order in orders:
        for old, new in [("28", "check31"), ("28", "check31-pair"), ("check31", "check31-pair")]:
            compare = [k for k in changes if (k["reference"], k["build"], k["order"], k["group"]) ==
                       (old, new, order, "fixtures")]
            assert len(compare) == 324
            transitions = [sum(k["prior_pass"] != k["current_pass"] and
                               k["current_pass"] == v for k in compare) for v in ["True", "False"]]
            slower = [sum(float(k[f]) > 0 for k in compare) for f in ["mech_ns", "c_ns", "ratio"]]
            rows.append([old + " → " + new, order, *transitions, *slower])
    table(["Change", "Order", "Gained", "Lost", "Mech slower", "C slower", "Mech/C rose"], rows)
    print("\n## Text records\n")
    print("Every cell gives per-call median µs as Mech / libdeflate, followed by the number of rounds "
          "Mech won out of twelve. The order changes both the build sequence and the fixture sequence.\n")
    for level in ("6", "12"):
        print("\n### Level " + level + "\n")
        rows = []
        keys = ("prefix-natural-1024", "reymont-prefix-1024", "prefix-natural-4096", "prefix-natural-8192")
        for case in keys:
            for policy in ("reuse", "fresh"):
                for order in orders:
                    cells = []
                    for build in builds:
                        k = one(data, level=level, case=case, policy=policy, order=order, build=build)
                        cells.append(f"{float(k['mech_ns'])/1000:.3f} / {float(k['c_ns'])/1000:.3f} ({k['mech_faster']})")
                    rows.append([case, policy, order, *cells])
        table(["Case", "Setup", "Order", *builds], rows)
    print("\n## Total timed work\n")
    print("Elapsed / process CPU seconds across both levels including the alternating controls. "
          "CPU includes worker threads. The [totals](results/totals.csv) include calls and worker starts.\n")
    rows = []
    for order in orders:
        for build in builds:
            for policy in ("reuse", "fresh"):
                actors, workers = [], []
                for actor, name in (("Mech", "mech_threads"), ("C", "c_threads")):
                    row = one(totals, order=order, policy=policy, build=build, actor=actor)
                    actors.append(" / ".join(f"{int(row[key])/1e9:.3f}" for key in ("elapsed_ns", "cpu_ns")))
                    workers.append(str(int(max(float(k[name]) for k in data if
                                   (k["build"], k["order"], k["policy"]) == (build, order, policy)))))
                rows.append([build, order, policy, *actors, " / ".join(workers)])
    table(["Build", "Order", "Setup", "Mech elapsed / CPU", "C elapsed / CPU", "Threads Mech / C"], rows)


if __name__ == "__main__":
    main()
