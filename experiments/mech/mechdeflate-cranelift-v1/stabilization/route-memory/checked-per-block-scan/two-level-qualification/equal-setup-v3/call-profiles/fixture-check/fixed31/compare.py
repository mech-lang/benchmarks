"""Collect and replay both fixture orders for the fixed-view admission checks."""
from collections import defaultdict
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "call-profiles/fixture-check"))
from check import records, Compiler, q
from paired_rounds import paired, write

NAMES = ("28", "check31", "check31-pair", "default28")
ORDERS = ("published", "reverse")


def verify(base):
    for name in NAMES:
        path = base / ("worker" + name)
        if name.startswith("check"):
            from check import freeze
            from argparse import Namespace
            args = Namespace(worker=path, compiler=base / "extent31/second/mech-cli.gz")
            frozen = json.loads((HERE.parent / name / "pin.json").read_bytes())
            q.require(freeze(args) == frozen, name)
        else:
            frozen = json.loads((ROOT / ("native" + name + ".json")).read_bytes())
            q.require(q.freeze(path, Compiler(base / "mech-cli-17b.gz")) == frozen, name)


def ordered(direction, items):
    return items if direction == ORDERS[0] else items[::-1]


def collect(base, inputs, raw):
    verify(base)
    files = {r["name"]: r for r in json.loads((inputs / "fixtures.json").read_bytes())}
    raw.mkdir()
    for direction in ORDERS:
        for name in ordered(direction, NAMES):
            with (raw / f"{direction}-{name}.txt").open("xb") as output:
                worker = base / ("worker" + name) / "paired"
                with subprocess.Popen([worker], stdin=subprocess.PIPE, stdout=output) as child:
                    for item in ordered(direction, records()):
                        child.stdin.write(q.packet(item, inputs, files))
                    child.stdin.close()
                    q.require(child.wait() == 0, name)
                print(direction, name, flush=True)
    verify(base)


def replay(raw, out):
    totals = defaultdict(lambda: [0, 0, 0, 0])
    rows = []
    for direction in ORDERS:
        for name in ordered(direction, NAMES):
            with (raw / f"{direction}-{name}.txt").open() as stream:
                for position, item in enumerate(ordered(direction, records())):
                    block = []

                    def capture():
                        for line in stream:
                            block.append(line)
                            yield line

                    summary = list(q.replay_case(capture(), item))
                    times = [{} for _ in range(item["rounds"])]
                    for line in block:
                        fields = line.split()
                        if fields[0] == "batch":
                            _, rnd, _, role, n, _, elapsed, cpu, starts = fields
                            role = int(role)
                            times[int(rnd)][role] = Fraction(int(elapsed), int(n))
                            actor = ("Mech", "C")[role // 2]
                            counts = totals[name, direction, q.POLICIES[role % 2], actor]
                            counts[0] += int(n)
                            counts[1] += int(elapsed)
                            counts[2] += int(cpu)
                            counts[3] += int(starts)
                    for role, row in enumerate(summary):
                        pairs = [(batch[role], batch[role + 2]) for batch in times]
                        rows.append(dict(build=name, order=direction, position=position, **row, **paired(pairs)))
                q.require(next(stream, None) is None, "trailing records")
    index = {(r["build"], r["order"], r["position"], r["policy"]): r for r in rows}
    q.require(len(rows) == len(index) == 2624, "fixture count")
    changes, counts = [], []
    for (name, direction, pos, policy), row in index.items():
        if not name.startswith("check"):
            continue
        for reference in (("28", "check31") if name == "check31-pair" else ("28",)):
            prior = index[(reference, direction, pos, policy)]
            for field in ("level", "group", "case", "input_bytes", "policy"):
                q.require(row[field] == prior[field], "mismatched comparison")
            delta = dict(reference=reference, build=name, order=direction, level=row["level"],
                         group=row["group"], case=row["case"], policy=policy,
                         prior_pass=prior["pass"], current_pass=row["pass"])
            for k in ("mech_ns", "mech_cpu_ns", "c_ns", "c_cpu_ns", "ratio"):
                delta[k] = row[k] - prior[k]
            changes.append(delta)
    for name in NAMES:
        for direction in ORDERS:
            for level in (6, 12):
                for policy in q.POLICIES:
                    g = [r for r in rows if (r["build"], r["order"], r["level"], r["policy"],
                         r["group"]) == (name, direction, level, policy, "fixtures")]
                    q.require(len(g) == 81, "missing fixtures")
                    counts.append(dict(build=name, order=direction, level=level, policy=policy,
                                       v3=sum(r["pass"] for r in g), paired=sum(r["paired_pass"] for r in g),
                                       both=sum(r["pass"] and r["paired_pass"] for r in g)))
    q.require(len(changes) == 1968, "change count")
    out.mkdir()
    write(out / "counts.csv", counts)
    write(out / "cases.csv", rows)
    write(out / "changes.csv", changes)
    write(out / "totals.csv", [dict(build=b, order=o, policy=p, actor=a, calls=n,
                                    elapsed_ns=w, cpu_ns=c, worker_starts=t)
                               for (b, o, p, a), (n, w, c, t) in totals.items()])


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    {"collect": collect, "replay": replay}[action](*map(Path, args))
