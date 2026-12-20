"""Summarize all changes in direction and all remaining misses from compare_configs.py."""
from decimal import Decimal
import csv
from pathlib import Path
import sys

directory = Path(sys.argv[1])
with (directory / "all.csv").open() as f:
    rows = list(csv.DictReader(f))
if (len(rows) != 376 or len({tuple(r[k] for k in ("level", "case", "policy", "group")) for r in rows}) != 376
        or sum(r["group"] == "alternating" for r in rows) != 4):
    raise ValueError("incomplete comparison")
scored = [r for r in rows if r["group"] != "alternating"]
panels = ("fixtures", "silesia")
levels = ("6", "12")
policies = ("reuse", "fresh")
histories = ("before", "previous", "default", "tuned")


def panel(level, policy, group):
    return [r for r in rows if (r["level"], r["policy"], r["group"]) == (level, policy, group)]


def score(data, key):
    return sum(r[key + "_pass"] == "True" for r in data)


def seconds(raw, field):
    return Decimal(raw[field]) / 10**9


with (directory / "totals.csv").open() as f:
    totals = list(csv.DictReader(f))
if len(totals) != 16:
    raise ValueError("missing totals")
with (directory / "changes.md").open("x") as f:
    def line(s=""):
        print(s, file=f)

    line("# M1 results under both setup policies")
    line()
    line("| Level | Setup | Panel | Baseline | Previous | Default | Tuned |")
    line("|---|---|---|---:|---:|---:|---:|")
    for lv in levels:
        for policy in policies:
            for group in panels:
                part = panel(lv, policy, group)
                if len(part) != {"fixtures": 81, "silesia": 12}[group]:
                    raise ValueError("missing input")
                numbers = [f"{score(part, k)}/{len(part)}" for k in histories]
                line(f"| {lv} | {policy} | {group} | " + " | ".join(numbers) + " |")
    line()
    line("Previous is the preceding tuned full run. Default and tuned use the current compiler. "
         f"Tuned passed **{score(scored, 'tuned')}/372** comparisons and default passed "
         f"**{score(scored, 'default')}/372**. The joint gate requires all 372. "
         "[Every time and change](all.csv) includes per-call elapsed time, process CPU and thread "
         "counts for both peers. [The full-file tables](README.md) report all 48 paired comparisons. "
         "Scheduling, code layout and the paired C timings can change between runs.")
    line()
    line("## Changes since the preceding tuned run")
    line()
    line("| Panel | Gained | Lost | Mech slower | C slower | Comparisons |")
    line("|---|---:|---:|---:|---:|---:|")
    for group in panels:
        part = [r for r in scored if r["group"] == group]
        flips = [r for r in part if r["previous_pass"] != r["tuned_pass"]]
        slower = [sum(float(r["tuned_minus_previous_" + k + "_ns"]) > 0 for r in part)
                  for k in ("mech", "c")]
        gained = score(flips, "tuned")
        line(f"| {group} | {gained} | {len(flips)-gained} | {slower[0]} | {slower[1]} | {len(part)} |")
    line()
    line("Each row below changed its verdict or still trails C. All numbers are elapsed ns per call. "
         "A positive change means that peer ran more slowly.")
    line()
    line("| Level | Setup | Case | Result | Previous Mech | Current Mech | Change | Current C | C change |")
    line("|---|---|---|---|---:|---:|---:|---:|---:|")
    for r in sorted(scored, key=lambda r: (int(r["level"]), r["policy"], int(r["input_bytes"]), r["case"])):
        if r["tuned_pass"] == r["previous_pass"] == "True":
            continue
        status = "gained" if r["tuned_pass"] == "True" else "lost" if r["previous_pass"] == "True" else "behind"
        fields = ("previous_mech_ns", "tuned_mech_ns", "tuned_minus_previous_mech_ns", "tuned_c_ns",
                  "tuned_minus_previous_c_ns")
        line(f"| {r['level']} | {r['policy']} | {r['case']} | {status} | "
             + " | ".join(f"{float(r[field]):,.2f}" for field in fields) + " |")
    line()
    line("## Total measured time including controls")
    line()
    line("Totals sum the raw measured intervals for each role. Maximum threads is the largest "
         "observed batch average, counting the caller and workers. CPU includes all workers.")
    line()
    line("| Build | Peer | Setup | Calls | Elapsed s | Process CPU s | Maximum threads |")
    line("|---|---|---|---:|---:|---:|---:|")
    for row in totals:
        build, actor, policy = (row[name] for name in ("build", "actor", "policy"))
        if build not in ("tuned", "default"):
            continue
        field = build + "_" + {"libdeflate": "c", "Mech": "mech"}[actor] + "_threads"
        threads = max(float(r[field]) for r in rows if r["policy"] == policy)
        line(f"| {build} | {actor} | {policy} | {row['calls']} | {seconds(row, 'elapsed_ns'):.3f} | "
             f"{seconds(row, 'process_cpu_ns'):.3f} | {threads:g} |")
    line()
    line("## Alternating input length")
    line()
    line("Ratio of the alternating reused median to the mean of the fixed empty and eight-literal "
         "medians. The alternating case uses the larger capacity. The same two fixed cases enter "
         "the fixture score. The controls have separate rows.")
    line()
    line("| Level | Default Mech | Default C | Tuned Mech | Tuned C |")
    line("|---|---:|---:|---:|---:|")
    for lv in levels:
        alternate, = panel(lv, "reuse", "alternating")
        fixed = [r for r in panel(lv, "reuse", "fixtures") if r["case"] in ("eight-literals", "empty")]
        if len(fixed) != 2:
            raise ValueError("missing controls")
        fields = [build + "_" + actor + "_ns" for build in ("default", "tuned") for actor in ("mech", "c")]
        line(f"| {lv} | " + " | ".join(f"{2*float(alternate[k])/sum(float(r[k]) for r in fixed):.3f}×"
                                       for k in fields) + " |")
