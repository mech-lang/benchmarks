"""Measure peak resident bytes in fresh M1 fixture processes."""

from argparse import ArgumentParser
from hashlib import sha256
from itertools import permutations
import json
import os
from pathlib import Path
from statistics import median


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("fixture_index", type=Path)
    cli.add_argument("report", type=Path)
    cli.add_argument("workers", nargs=3, type=Path)
    args = cli.parse_args()
    fixture = next(row for row in json.loads(args.fixture_index.read_bytes()) if row["name"] == "prefix-natural-1048576")
    actors = {worker.parent.name: worker.resolve() for worker in args.workers}
    assert len(actors) == 3
    results = {actor: [] for actor in actors}
    orders = list(permutations(actors))
    with open(os.devnull, "wb") as discard:
        for order in orders:
            for actor in order:
                worker = actors[actor]
                argv = [str(worker), fixture["input"], fixture["prefix"], str(fixture["capacity"]), "--verify"]
                actions = [(os.POSIX_SPAWN_DUP2, discard.fileno(), 1)]
                pid = os.posix_spawn(worker, argv, os.environ, file_actions=actions)
                child, status, resource = os.wait4(pid, 0)
                assert child == pid and os.waitstatus_to_exitcode(status) == 0, (actor, status)
                results[actor].append(resource.ru_maxrss)
    workers = {name: sha256(worker.read_bytes()).hexdigest() for name, worker in actors.items()}
    medians = {name: median(sizes) for name, sizes in results.items()}
    args.report.write_text(json.dumps({"fixture": fixture["name"], "input_sha256": fixture["input_sha256"],
                                      "worker_sha256": workers, "orders": orders, "peak_rss_bytes": results,
                                      "median_peak_rss_bytes": medians}, indent=2) + "\n")
    print(medians, flush=True)


if __name__ == "__main__":
    main()
