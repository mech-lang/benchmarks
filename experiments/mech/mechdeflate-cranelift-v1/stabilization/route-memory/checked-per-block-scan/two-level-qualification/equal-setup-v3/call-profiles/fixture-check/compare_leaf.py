"""Replay a runtime trial and compare it to the two full reference builds and its parent."""
from pathlib import Path
import argparse
import csv
from statistics import median
import tempfile

from compare import KEYS, totals
from paired_rounds import audit, write
from short24 import deltas, probe
import verify24 as verify

HERE = Path(__file__).resolve().parent
PANEL = HERE / "short24"
FULL = HERE.parents[1] / "results"


def derive(tag, parent, target, temp):
    trial = "check" + tag
    ref, new = map(verify.build, (parent, trial))
    verify.same(new[0], ref[0])
    verify.same(new[2:], ref[2:])
    verify.same((HERE / parent / "checks/dependencies.sha256").read_bytes(),
                (HERE / trial / "checks/dependencies.sha256").read_bytes())
    verify.replay(trial, temp)
    target.mkdir()
    paths = {build + year: FULL / ("m1-native" + prefix + year)
             for year in ("17", "28") for build, prefix in (("default", "default"), ("tuned", ""))}
    for name in dict.fromkeys(("check24f", "check24g", "check26", parent, trial)):
        paths[name] = HERE / name / "m1"
    table, summary, sums = {}, [], []
    for label, directory in paths.items():
        data = [r for r in audit(directory, directory.parent == FULL) if r["group"] != "silesia"]
        keyed = {tuple(r[k] for k in KEYS): dict(build=label, **r) for r in data}
        verify.same(len(data), 328)
        verify.same(len(keyed), 328)
        if table:
            verify.same(keyed.keys(), table["default17"].keys())
        table[label] = keyed
        for role, s in sorted(totals(directory / "raw.txt").items()):
            sums.append(dict(build=label, policy=("reuse", "fresh")[role % 2],
                             codec=("Mech", "C")[role // 2], calls=s[0], elapsed_ns=s[1],
                             process_cpu_ns=s[2], max_threads=s[3]))
        for level in (6, 12):
            for policy in ("reuse", "fresh"):
                rows = [r for r in data if int(r["level"]) == level and r["policy"] == policy
                        and r["group"] == "fixtures"]
                verify.same(len(rows), 81)
                summary.append(dict(build=label, level=level, policy=policy,
                                    v3=sum(r["pass"] for r in rows),
                                    paired=sum(r["paired_pass"] for r in rows),
                                    both=sum(r["pass"] and r["paired_pass"] for r in rows)))
    write(target / "totals.csv", sums)
    write(target / "counts.csv", summary)
    comparisons = []
    for k, row in table[trial].items():
        for label, series in table.items():
            if label == trial:
                continue
            prior = series[k]
            out = dict(zip(KEYS, k), reference=label, trial=trial)
            for field in row:
                if field not in KEYS and field != "build":
                    out["old_" + field], out["new_" + field] = prior[field], row[field]
                    if field.endswith("_ns"):
                        out["change_" + field] = row[field] - prior[field]
            comparisons.append(out)
    write(target / "changes.csv", comparisons)
    print([r for r in summary if r["build"] == trial])
    print("Codegen, runtime, wrapper, source and tests", verify.patch_lines(trial))
    probe.BUILDS = (trial,)
    short = temp / "panel"
    probe.replay(PANEL / ("raw" + tag), short)
    for name in ("ledger.csv", "totals.csv"):
        verify.same(verify.digest(short / name), verify.digest(PANEL / ("results" + tag) / name))
    reference = PANEL / ("results" if parent in ("check24f", "check24g") else "results" + parent[5:])
    deltas.compare(reference, parent, short, trial, target / "short.csv")
    with (short / "ledger.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["policy"] == "reuse"]
    times = [float(r["mech_ns"]) for r in rows]
    print("Reused short wins", sum(r["pass"] == r["paired_pass"] == "True" for r in rows),
          "of", len(rows), "min, median, max", min(times), median(times), max(times))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag")
    parser.add_argument("parent")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    saved = HERE / ("results" + args.tag)
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        dest = saved if args.write else root / "results"
        derive(args.tag, args.parent, dest, root)
        if not args.write:
            for p in dest.glob("*.csv"):
                verify.same(verify.digest(p), verify.digest(saved / p.name))
