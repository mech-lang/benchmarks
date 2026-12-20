"""Run and replay the fixture portion of v3 for runtime development."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "history-workers"))
from compressed_cli import Compiler
import qualify as q


def freeze(args):
    return dict(protocol="development-fixtures-v1",
                sources={path: q.sha(HERE / path) for path in ("check.py", "PLAN.md")},
                v3=q.freeze(args.worker, Compiler(args.compiler)))


def records():
    rows = [r for r in q.inventory() if r["group"] != "silesia"]
    q.require(len(rows) == 164, "fixture inventory")
    return rows


def collect(args, pin):
    files = {r["name"]: r for r in json.loads((args.inputs / "fixtures.json").read_bytes())}
    args.output.mkdir()
    with (args.output / "raw.txt").open("xb") as out, (args.output / "stderr.txt").open("xb") as err:
        with subprocess.Popen([args.worker / "paired"], stdin=subprocess.PIPE, stdout=out, stderr=err) as p:
            for record in records():
                p.stdin.write(q.packet(record, args.inputs, files))
            p.stdin.close()
            q.require(p.wait() == 0, "worker failed")
    q.require(freeze(args) == pin, "build changed during collection")


def score(path):
    with (path / "raw.txt").open() as f:
        rows = [row for record in records() for row in q.replay_case(f, record)]
        q.require(not f.read() and len(rows) == 328, "trailing or missing data")
    with (path / "ledger.csv").open("x") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    for level in (6, 12):
        for policy in q.POLICIES:
            scored = [r for r in rows if (r["level"], r["policy"], r["group"]) ==
                      (level, policy, "fixtures")]
            q.require(len(scored) == 81, "incomplete fixture group")
            print(level, policy, sum(r["pass"] for r in scored), "/ 81")
    return int(any(not r["pass"] for r in rows if r["group"] == "fixtures"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("freeze", "collect", "replay"))
    parser.add_argument("pin", type=Path)
    for name in ("compiler", "worker", "inputs", "output"):
        parser.add_argument("--" + name, type=Path)
    args = parser.parse_args()
    if args.mode == "freeze":
        data = freeze(args)
        with args.pin.open("x") as f:
            json.dump(data, f, indent=2, sort_keys=True)
            print(file=f)
        return 0
    data = json.loads(args.pin.read_bytes())
    q.require(data["protocol"] == "development-fixtures-v1", "wrong protocol")
    for name, digest in data["sources"].items():
        q.require(q.sha(HERE / name) == digest, name)
    for name, digest in data["v3"]["sources"].items():
        q.require(q.sha(q.RECORDS if name == q.RECORDS.name else q.HERE / name) == digest, name)
    q.require(q.sha(q.MATCHED / "paired.c") == data["v3"]["shared"], "matched source")
    if args.mode == "collect":
        q.require(data == freeze(args), "unfrozen build or host")
        collect(args, data)
    return score(args.output)


if __name__ == "__main__":
    sys.exit(main())
