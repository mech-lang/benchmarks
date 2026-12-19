"""Report each decision with its denominator. Run after replay."""
from collections import Counter
import csv
import json
from pathlib import Path
import sys

base = Path(__file__).resolve().parent
extracted = Path(sys.argv[1])


def rows(path, total):
    with path.open(newline="") as f:
        values = list(csv.DictReader(f))
    if not values or len(values) != total:
        raise ValueError(f"{path} inventory")
    return values


def check(condition, label):
    if not condition:
        raise ValueError(label)


def counts(label, values):
    print(label, sum(values), "/", len(values))


bounds = rows(extracted/"formal/level6-bounds.csv",186)
pairs = rows(extracted/"formal/level12-paired.csv",558)
legs = rows(extracted/"formal/level12-legs.csv",1116)
counts("L6 upper below 1", [float(r["upper"]) < 1 for r in bounds])
counts("L12 score below 1", [float(r["change_percent"]) < 0 for r in pairs])
counts("L12 individual legs below 1", [float(r["change_percent"]) < 0 for r in legs])
print("Largest upper",max(bounds,key=lambda r:float(r["upper"])))
print("Largest paired score",max(pairs,key=lambda r:float(r["change_percent"])))
for r in legs:
    if float(r["change_percent"]) >= 0:
        print("L12 leg miss",r)

public = json.loads((base/"public.json").read_bytes())
for level in ("6","12"):
    for method, obj in public[level].items():
        check(obj["total"] == (12 if method=="direct_silesia" else 81), method)
        check(len(obj["misses"]) + obj["wins"] == obj["total"], method)
        print("Original",level,method,obj["wins"],"/",obj["total"])

matched = rows(extracted/"account/ledger.csv",1238)
diff = rows(extracted/"comparison.csv",1238)
for level in ("6","12"):
    for study, total in (("fixtures",81),("silesia",12)):
        for policy in ("fresh","reuse"):
            sample = [r for r in matched if (r["panel"],r["level"],r["study"],r["policy"])==("main",level,study,policy)]
            check(len(sample)==total and len({r['case'] for r in sample})==total, "primary")
            meas = [[float(r["B_"+k]) < 1 for r in sample] for k in ("ratio","mech_first","c_first","upper")]
            print("Matched",level,study,policy,"median, Mech first, C first, upper",*[sum(v) for v in meas],"/",total)
            for r in sample:
                if float(r["B_ratio"]) >= 1:
                    print("Miss",r["case"],r["B_ratio"],r["B_lower"],r["B_upper"])
print("Matched observations across panels with repeats",Counter((r['panel'],r['B_slower'],r['B_tied']) for r in matched))
for key in ("B_order_split","B_visit_split","B_unresolved"):
    counts(key,[r[key]=="True" for r in matched])
for key in ("win_to_nonwin","nonwin_to_win"):
    counts("From prior "+key,[int(r[key]) for r in diff])
    counts("From prior, primary "+key,[int(r[key]) for r in diff if r["panel"]=="main" and r["study"] in ("fixtures","silesia")])
