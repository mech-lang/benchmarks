"""Compare every matched lifetime and every diagnostic publication."""
import csv
from collections import defaultdict, Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "call-profiles"))
from compare_candidates import index, totals, KEY, VALUES


def pages(directory):
    d = defaultdict(Counter)
    seen = set()
    for row in csv.DictReader((directory/"counts.csv").open()):
        rep, name = int(row.pop("replicate")), row.pop("case")
        fingerprint = row.pop("output_sha256")
        key = (rep, name, fingerprint)
        if key in seen or rep not in range(3):
            raise ValueError(key)
        seen.add(key)
        d[name].update({k:int(v) for k, v in row.items()})
    if len(seen) != 36 or len(d) != 12:
        raise ValueError("incomplete counter run")
    d["All"] = sum(d.values(), Counter())
    return d, seen


def compare(before, after, diagnostics, out):
    a, b = index(before), index(after)
    p, keys = pages(HERE/"repeat-before")
    q, other = pages(diagnostics)
    if a.keys() != b.keys() or keys != other or {r[2] for r in a if r[1] == 'silesia'} != set(p)-{'All'}:
        raise ValueError("mismatched files, policies or bitstreams")
    out.mkdir()
    with (out/"pages.csv").open("x") as f:
        w = csv.writer(f, lineterminator="\n")
        cols = p["All"].keys()
        w.writerow(["case", *(x+"_"+k for x in ["before","after"] for k in cols)])
        for name in p:
            w.writerow([name, *(side[name][k] for side in (p,q) for k in cols)])
    with (out/"all.csv").open("x") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([*KEY, *(x+"_"+k for x in ["before","after"] for k in VALUES),
                    "mech_delta_ns","mech_pct","c_delta_ns","c_pct"])
        for key in a:
            delta = []
            for name in ["mech_ns", "c_ns"]:
                x,y = float(a[key][name]),float(b[key][name])
                delta += [y-x,100*(y/x-1)]
            w.writerow([*key, *(row[key][k] for row in (a,b) for k in VALUES), *delta])
    with (out/"totals.csv").open("x") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["run","implementation","policy","calls","elapsed_ns","cpu_ns","thread_starts"])
        for label, path in [("before",before),("after",after)]:
            for i, values in enumerate(totals(path)):
                w.writerow([label, "Mech" if i<2 else "libdeflate", "fresh" if i%2 else "reuse", *values])
    with (out/"README.md").open("x") as f:
        def line(s=""):
            print(s,file=f)
        line("# Full-file results on Apple M1")
        line()
        line("Both implementations reuse setup in reuse rows and create and destroy it in fresh rows. "
             "Each cell below compares median elapsed milliseconds. A positive change is slower. "
             "Process CPU includes workers. The thread figure includes the caller. "
             "See [all 376 pairs](all.csv) and [total measured CPU and elapsed time](totals.csv).")
        line()
        line("## Prepared pages at Level 6")
        line()
        line("A page counts once if any pin disagrees with its floor. A page can pass a different pin. "
             "The last two columns count pages with no successful pin among those rejected. "
             "See [all counters](pages.csv) for unavailable and repeated pins. These are untimed runs, three per file.")
        line()
        line("| File | Before | After | Before only rejected | After only rejected |")
        line("|---|---:|---:|---:|---:|")
        for name in p:
            def frac(side):
                r=side[name]
                return f"{r['rejected']:,} / {r['prepared']:,} ({r['rejected']/r['prepared']:.1%})" if r['prepared'] else "0 / 0"
            line(f"| {name} | {frac(p)} | {frac(q)} | {p[name]['rejected_only']:,} | {q[name]['rejected_only']:,} |")
        for level in ("6","12"):
            for policy in ("reuse","fresh"):
                line()
                line(f"## Level {level}, {policy}")
                line()
                line("| File | Mech ms | Δ ms | Δ % | Mech CPU ms | Threads | libdeflate ms | libdeflate CPU ms | Threads | Faster after |")
                line("|---|---:|---:|---:|---:|---:|---:|---:|---:|---|")
                for key in a:
                    if key[:2]!=(level,"silesia") or key[-1]!=policy:
                        continue
                    def pair(col):
                        unit = 1 if col.endswith("threads") else 1e6
                        return [float(r[key][col])/unit for r in (a,b)]
                    def show(col):
                        return " → ".join(format(t,"g" if col.endswith("threads") else ".3f") for t in pair(col))
                    x,y=pair("mech_ns")
                    winner="Mech" if b[key]["pass"]=="True" else "libdeflate"
                    line(f"| {key[2]} | {show('mech_ns')} | {y-x:+.3f} | {100*(y/x-1):+.2f}% | "
                         f"{show('mech_cpu_ns')} | {show('mech_threads')} | {show('c_ns')} | "
                         f"{show('c_cpu_ns')} | {show('c_threads')} | {winner} |")


if __name__ == "__main__":
    compare(*map(Path,sys.argv[1:]))
