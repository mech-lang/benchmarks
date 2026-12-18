"""Report individual release outcomes. This does not replace verify-release.py."""
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import statistics as stats
import sys

DIRECTIONS = ("forward", "reverse")
CHANNELS = {"fixtures": 81, "silesia": 12}
REL = "archive/libdeflate"


def need(test, what):
    if not test:
        raise ValueError(what)


def obj(file):
    return json.loads(file.read_bytes())


def records(file):
    with file.open(newline="") as f:
        return list(csv.DictReader(f))


def save(file, rows):
    need(rows, file)
    with file.open("x", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def outcome(change):
    need(math.isfinite(change), "invalid score")
    return "faster" if change < 0 else "slower" if change > 0 else "tie"


def summarize(rows, key):
    print(key, len(rows), dict(Counter(r["decision"] for r in rows)))


def six(directory, verdict, out):
    source = obj(directory/"summary.json")
    need(source["simultaneous_rank"] == verdict["rank"] == 3, "joint rank")
    sessions = sorted(directory.glob("session-*.jsonl.gz"))
    need(len(sessions) == 21, "session total")
    individual = defaultdict(list)
    observed = []
    for session in sessions:
        with gzip.open(session, "rt") as f:
            lines = [json.loads(line) for line in f]
        need(len(lines) == 188, session)
        keys = set()
        for line in lines[1:-1]:
            key = (line["suite"], line["case"], line["order"])
            need(key not in keys, "duplicate observation")
            keys.add(key)
            raw = line["row"]
            times = [b["ns"] for b in raw["blocks"]]
            need(times and all(min(b.values()) > 0 for b in times), "nonpositive duration")
            ratio = stats.geometric_mean(b["mech"]/b["libdeflate"] for b in times)
            need(raw["paired_time_over_libdeflate"]["mech"] == ratio, key)
            individual[key].append(ratio)
            observed.append(dict(session=lines[0]["schedule"]["session"],suite=key[0],case=key[1],
                                 order=key[2],ratio=ratio,decision=outcome(ratio-1)))
    need(len(observed) == verdict["orders"] == 3906, "observations")
    table = []
    for suite, count in CHANNELS.items():
        cases = source["results"][suite]["cases"]
        need(len(cases) == count, "Level 6 case inventory")
        for name, data in sorted(cases.items()):
            for order in DIRECTIONS:
                score = data["orders"][order]
                sample = sorted(individual.pop((suite,name,order)))
                need(len(sample) == 21, "Level 6 repetition count")
                lower, upper = sample[2], sample[-3]
                need([lower,upper] == score["confidence_95_simultaneous"], "simultaneous interval")
                need(stats.median(sample) == score["median_time_over_libdeflate"], "point estimate")
                table.append(dict(suite=suite,case=name,order=order,median=sample[10],lower=lower,
                                  upper=upper,session_wins=sum(x < 1 for x in sample),
                                  decision="passes" if upper < 1 else "miss"))
    misses = {(r["suite"],r["case"],r["order"]) for r in table if r["upper"]>=1}
    need(not individual and len(table)==186, "Level 6 matrix")
    need(misses == {(r["suite"], r["case"], r["order"]) for r in verdict["failed"]}, "Level 6 failures")
    need(verdict["passed"] == (not misses), "Level 6 verdict")
    save(out/"level6-observations.csv", observed)
    save(out/"level6-bounds.csv", table)
    summarize(table, "Level 6 bounds")
    return not misses


def twelve(directory, verdict, out, brief):
    results = obj(directory/"summary.json")["results"]
    slots = []
    scores = []
    calls = 0
    sessions = sorted(directory.glob("session-*"))
    need(len(sessions)==3, "Level 12 sessions")
    for session in sessions:
        for direction in DIRECTIONS:
            legs = []
            for swap in ("A","B"):
                root = session/(direction+"-"+swap)
                data = obj(root/"completed.json")
                receipt = obj(root/"fixtures/complete.json")
                need(receipt["timed_calls"]==491328 and len(receipt["rows"])==81, "leg coverage")
                calls += receipt["timed_calls"]
                for name, digest in receipt["rows"]:
                    path = root/"fixtures"/name/"raw.tsv.gz"
                    need(hashlib.sha256(path.read_bytes()).hexdigest()==digest, path)
                need((data["leg"],data["session"],data["order"])==(swap,session.name,direction), root)
                legs.append(data["cases"])
            for suite, count in CHANNELS.items():
                group = results[suite][session.name][direction]
                need(len(group["cases"])==count and all(set(leg[suite])==set(group["cases"]) for leg in legs), suite)
                for name, score in sorted(group["cases"].items()):
                    case = dict(session=session.name,order=direction,suite=suite,case=name)
                    ratios = []
                    for swap, leg in zip(("A","B"),legs,strict=True):
                        entry = leg[suite][name]
                        ratios.append(entry["logs"][REL])
                        change = 100*math.expm1(ratios[-1])
                        slots.append(dict(**case,leg=swap,archive_ns=entry["ns"]["archive"],
                                          libdeflate_ns=entry["ns"]["libdeflate"],
                                          change_percent=change,decision=outcome(change)))
                    change = 100*math.expm1(stats.fmean(ratios))
                    need(change==score["change_percent"][REL], "paired score")
                    scores.append(dict(**case,change_percent=change,decision=outcome(change),
                                       leg_misses=sum(x >= 0 for x in ratios)))
    need(len(scores)==558 and len(slots)==1116 and calls==5895936, "Level 12 matrix")
    missed = [r for r in scores if r["change_percent"]>=0]
    key = lambda r: (r["session"],r["order"],r["suite"],r["case"])
    need(sorted(map(key, missed))==sorted(map(key,verdict["failed"])), "Level 12 failures")
    need(verdict["individual_nonwins"]==sum(r["change_percent"]>=0 for r in slots), "leg misses")
    need(not verdict["zero_ticks"] and verdict["passed"] == (not missed), "Level 12 verdict")
    original = {r["case"] for r in records(brief/"comparisons.csv") if r["panel"]=="mixed" and r["study"]=="fixtures"}
    focus = [r for r in scores if r["suite"]=="fixtures" and r["case"] in original]
    xray = [r for r in scores if r["suite"]=="silesia" and r["case"]=="x-ray"]
    need(len(original)==5 and len(focus)==30 and len(xray)==6, "exposed regressions")
    save(out/"level12-paired.csv", scores)
    save(out/"level12-legs.csv", slots)
    save(out/"level12-previous.csv", focus+xray)
    for items, label in ((scores,"paired scores"),(slots,"legs"),(focus,"prior fixtures"),(xray,"x-ray")):
        summarize(items, "Level 12 "+label)
    print("Level 12 timed fixture calls", calls)
    return not missed


def history(brief, ledger, out):
    def key(row):
        return (row["level"], row["study"].replace("size_scan","size"), row["case"], row["input_bytes"],
                row["prefix_bytes"], row["input_sha256"], row["prefix_sha256"],
                row.get("policy") or row["contexts"].replace("reused","reuse"))
    main = [r for r in records(ledger) if r["panel"]=="main"]
    mapped = {key(r):r for r in main}
    need(len(main)==len(mapped)==804, "complete main panel")
    rows = []
    for inventory, count in (("matched-fixtures",40), ("extended",206)):
        old = records(brief/"history"/(inventory+".csv"))
        need(len(old)==count and len({key(r) for r in old})==count, "old coverage")
        for prev in old:
            now = mapped[key(prev)]
            rows.append(dict(inventory=inventory,prior_ratio=prev["mech_over_c"],prior_flag=prev["flag"],**now))
    save(out/"historical-crosswalk.csv",rows)
    print("Historical row matches",len(rows))


def main(root, brief, out):
    out.mkdir()
    v = obj(root/"verdict.json")
    need(v["level12_fixture_protocol"]=="mechdeflate.level12.fixture-batch.v2", "protocol")
    need(all(v["states"][k]=="passed" for k in ("integrity","compiler","functional")), "incomplete gates")
    l6 = six(root/"level6-full",v["level6"],out)
    l12 = twelve(root/"level12-full",v["level12"],out,brief)
    need(v["overall"]==("accepted" if l6 and l12 else "rejected"),"inconsistent outcome")
    print("Recorded formal verdict",v["overall"])


if __name__=="__main__":
    if sys.argv[1]=="history":
        history(*map(Path,sys.argv[2:]))
    else:
        main(*map(Path,sys.argv[1:]))
