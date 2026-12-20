"""Repeat the 0–32 byte v3 records in forward and reverse order with the frozen workers."""
from collections import defaultdict
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "history-workers"))
sys.path.insert(0, str(ROOT / "call-profiles/fixture-check"))
from compressed_cli import Compiler
from paired_rounds import paired, q, write

ORDERS = ("forward", "reverse")
BUILDS = ("28", "default28")


def records(order):
    rows = [r for r in q.inventory() if int(r["input_bytes"]) <= 32]
    q.require(len(rows) == 16 and all(r["rounds"] == 12 for r in rows), "case inventory")
    return rows if order == "forward" else rows[::-1]


def inputs(stage, order):
    files = {r["name"]: r for r in json.loads((stage / "fixtures.json").read_bytes())}
    return b"".join(q.packet(r, stage, files) for r in records(order))


def workers(base):
    paths = {}
    for name in BUILDS:
        path = base / ("worker" + name)
        freeze = q.freeze(path, Compiler(base / "mech-cli-17b.gz"))
        q.require(freeze == json.loads((ROOT / f"native{name}.json").read_bytes()), "worker pin")
        paths[name] = path / "paired"
    return paths


def collect(base, stage, output):
    paths = workers(base)
    output.mkdir()
    for order in ORDERS:
        data = inputs(stage, order)
        for name in (BUILDS if order == "forward" else BUILDS[::-1]):
            with (output / f"{name}-{order}.txt").open("xb") as f:
                subprocess.run([paths[name]], input=data, stdout=f, check=True)
    workers(base)


def read(stream, items, name, order, totals, rounds):
    for position, item in enumerate(items):
        captured = []

        def track():
            for line in stream:
                captured.append(line)
                yield line

        results = list(q.replay_case(track(), item))
        if int(item["input_bytes"]) > 32:
            continue
        batches = [{} for _ in range(item["rounds"])]
        for line in captured:
            fields = line.split()
            if fields[0] != "batch":
                continue
            _, rnd, _, role, n, _, wall, cpu, starts = fields
            role = int(role)
            batches[int(rnd)][role] = Fraction(int(wall), int(n))
            actor = "Mech" if role < 2 else "C"
            policy = q.POLICIES[role % 2]
            row = totals[name, order, policy, actor]
            row[0] += int(n)
            row[1] += int(wall)
            row[2] += int(cpu)
            row[3] = max(row[3], 1 + int(starts))
            rounds.append(dict(build=name, order=order, position=position, case=item["case"],
                               level=item["level"], policy=policy, actor=actor, round=rnd,
                               calls=n, elapsed_ns=wall, cpu_ns=cpu, threads=1 + int(starts)))
        for role, result in enumerate(results):
            pairs = [(b[role], b[role + 2]) for b in batches]
            yield dict(build=name, order=order, position=position, **result, **paired(pairs))
    q.require(next(stream, None) is None, "trailing observations")


def replay(folder, output):
    rows, rounds = [], []
    totals = defaultdict(lambda: [0, 0, 0, 0])
    for name in BUILDS:
        for order in ("original", *ORDERS):
            original = order == "original"
            source = (ROOT / "results" / ("m1-native" + name) / "raw.txt"
                      if original else folder / f"{name}-{order}.txt")
            with source.open() as f:
                rows.extend(read(f, q.inventory() if original else records(order),
                                 name, order, totals, rounds))
    q.require(len(rows) == 192 and len(rounds) == 4608, "incomplete short panel")
    output.mkdir()
    write(output / "cases.csv", rows)
    write(output / "rounds.csv", rounds)
    write(output / "totals.csv", [dict(build=b, order=o, policy=p, actor=a, calls=n,
                                       elapsed_ns=wall, cpu_ns=cpu, max_threads=t)
                                  for (b, o, p, a), (n, wall, cpu, t) in totals.items()])


if __name__ == "__main__":
    operation, *args = sys.argv[1:]
    {"collect": collect, "replay": replay}[operation](*map(Path, args))
