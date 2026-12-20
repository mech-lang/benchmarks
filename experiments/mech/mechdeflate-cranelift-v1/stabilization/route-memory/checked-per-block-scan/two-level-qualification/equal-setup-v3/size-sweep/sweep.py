"""Freeze and score the complete mid-file panel with the equal setup v3 worker."""
import argparse
import csv
import json
from pathlib import Path
import struct
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import qualify as q
import routes

PLAN = "3fb4d98d68a3164e7a8c12d153790b7e86e79d7257195a97af200059edee7641"


def cases(source):
    q.require(q.sha(source) == PLAN, "qualification 04 case plan")
    with (HERE / "routes.csv").open() as f:
        witnesses = {(r["case"], r["sha256"]): r for r in csv.DictReader(f)}
    records = [r for r in json.loads(source.read_bytes())["cases"]
               if r["level"] == 6 and r["study"] == "size"]
    q.require(len(records) == len(witnesses) == 120, "size panel")
    for record in records:
        key = record["case"], record["input_sha256"]
        proof = witnesses.pop(key)
        n = record["input_bytes"]
        q.require(n == int(proof["bytes"]) and record["prefix_bytes"] == 0, "geometry")
        r = dict(case=key[0], source=key[1], prefix=record["prefix_sha256"], prefix_bytes=0,
                 group="size", level=6, alt=n, input_bytes=n, capacity=record["capacity"],
                 rounds=8, calls=1, route=proof["reason"], previous=proof["historical_B_ratio"])
        for actor in ["mech", "c"]:
            r[actor + "_bytes"], r[actor + "_sha"] = map(str, record[actor])
        yield r
    q.require(not witnesses, "missing case")


def source_data(corpus, row):
    path = corpus / row["case"]
    with path.open("rb") as f:
        f.seek(path.stat().st_size // 2 - 65536)
        data = f.read(row["input_bytes"])
    q.require(len(data) == row["input_bytes"] and routes.sha(data) == row["source"]
              and routes.sha(b"") == row["prefix"], "panel bytes")
    return data


def freeze(a):
    build = q.freeze(a.worker, a.compiler)
    return dict(label=a.label, build=build, sources={p: q.sha(HERE / p) for p in (
        "sweep.py", "serial_config.py", "routes.py", "routes.csv", "SWEEP.md")}, cases=PLAN)


def collect(a, rows):
    a.output.mkdir()
    with (a.output/"raw.txt").open("xb") as raw, (a.output/"stderr.txt").open("xb") as err:
        with subprocess.Popen([a.worker/"paired"], stdin=subprocess.PIPE, stdout=raw, stderr=err) as p:
            for r in rows:
                n = r["input_bytes"]
                data = source_data(a.corpus, r)
                p.stdin.write(struct.pack("<7I", n, 0, r["capacity"], 6, n,
                                          r["rounds"], r["calls"]) + data)
            p.stdin.close()
            q.require(p.wait() == 0, "consumer")


def score(path, rows, label):
    results = []
    with (path/"raw.txt").open() as f:
        for r in rows:
            # The v3 plan carries the original decimal fields from its CSV.
            record = {**r, **{key: str(r[key]) for key in ('input_bytes', 'prefix_bytes', 'capacity')}}
            for result in q.replay_case(f, record):
                if label == "serial":
                    q.require(result["mech_threads"] == 1, "unexpected worker")
                result.update(route=r["route"], historical_reuse_ratio=r["previous"])
                results.append(result)
        q.require(not f.read() and len(results) == 240, "coverage")
    with (path/"ledger.csv").open("x") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(results)
    for policy in q.POLICIES:
        wins = sum(r["pass"] for r in results if r["policy"] == policy)
        print(label, policy, wins, "/ 120")
    return int(any(not r["pass"] for r in results if r["policy"] == "reuse"))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("freeze", "collect", "replay"))
    p.add_argument("label", choices=("serial", "threaded"))
    p.add_argument("pin", type=Path)
    for option in ("suite", "corpus", "worker", "compiler", "output"):
        p.add_argument("--" + option, type=Path, required=option == "suite")
    a = p.parse_args()
    rows = list(cases(a.suite))
    if a.mode == "freeze":
        pin = freeze(a)
        with a.pin.open("x") as f:
            json.dump(pin, f, sort_keys=True, indent=2)
            print(file=f)
    else:
        pin = json.loads(a.pin.read_bytes())
        q.require(pin["label"] == a.label and pin["cases"] == PLAN, "pin")
        for name, sha in pin["sources"].items():
            q.require(q.sha(HERE/name) == sha, name)
        q.require(q.sha(q.MATCHED/"paired.c") == pin["build"]["shared"], "shared consumer")
        for name, sha in pin["build"]["sources"].items():
            q.require(q.sha(q.RECORDS if name == q.RECORDS.name else q.HERE/name) == sha, name)
        if a.mode == "collect":
            q.require(pin == freeze(a), "worker or host changed")
            collect(a, rows)
            q.require(pin == freeze(a), "worker changed during collection")
        sys.exit(score(a.output, rows, a.label))
