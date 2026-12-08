"""Check the recorded timing blocks and recompute the confidence intervals."""

from argparse import ArgumentParser
import gzip
from hashlib import sha256
import itertools
import json
from math import isclose
from pathlib import Path
from runpy import run_path
from statistics import geometric_mean, median
import tarfile


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    report = Path(__file__).resolve().parent
    plan = json.loads((report / "plan.json").read_text())
    verified = json.loads((report / "verified.json").read_text())
    reader = run_path(str(report / "confirm.py"))
    assert plan["sessions"] == reader["SESSIONS"] and plan["cycles"] == reader["CYCLES"]
    orders = reader["ORDERS"]
    actors = ("mech", "libdeflate")
    actor_orders = set(itertools.permutations(actors))
    observed = []
    recording = json.loads((report / "observation-hashes.json").read_text())
    with tarfile.open(report / "sessions.tar.gz") as archive:
        expected = [f"session-{scheduled['session']:02}.jsonl.gz" for scheduled in plan["schedule"]]
        assert archive.getnames() == expected
        for name, scheduled in zip(expected, plan["schedule"], strict=True):
            compressed = archive.extractfile(name).read()
            assert sha256(compressed).hexdigest() == recording[name]
            blocks = [json.loads(line) for line in gzip.decompress(compressed).splitlines()]
            assert blocks[0]["schedule"] == scheduled and blocks[-1]["elapsed_seconds"] > 0
            session = {suite: {direction: {} for direction in orders} for suite in verified}
            recorded_traversals = []
            for entry in blocks[1:-1]:
                suite, order, case, row = (entry[key] for key in ("suite", "order", "case", "row"))
                if not recorded_traversals or recorded_traversals[-1] != (suite, order):
                    recorded_traversals.append((suite, order))
                assert case in verified[suite] and case not in session[suite][order]
                assert row["calls_per_block"] >= 1 and set(row["warmup_ns"]) == set(actors)
                assert all(value > 0 for value in row["warmup_ns"].values())
                samples = row["blocks"]
                seq = [tuple(sample["order"]) for sample in samples]
                assert set(seq) == actor_orders and len(seq) == 2 * plan["cycles"]
                for actor in actors:
                    ratios = [sample["ns"][actor] / sample["ns"]["libdeflate"] for sample in samples]
                    assert isclose(geometric_mean(ratios), row["paired_time_over_libdeflate"][actor], rel_tol=1e-15)
                    times = [sample["ns"][actor] for sample in samples]
                    assert all(ns > 0 for ns in times)
                    assert median(times) / row["calls_per_block"] == row["median_ns_per_call"][actor]
                session[suite][order][case] = row
            assert recorded_traversals == list(itertools.product(scheduled["suites"], scheduled["orders"]))
            for suite, directions in session.items():
                for direction, cases in directions.items():
                    names = list(verified[suite])
                    assert list(cases) == (names if direction == "forward" else names[::-1])
            observed.append(session)
    args.output.mkdir()
    reader["summarize"](args.output, verified, observed)
    assert (args.output / "summary.json").read_bytes() == (report / "summary.json").read_bytes()
    print("Every timing block and confidence interval matches the archived evidence.")


if __name__ == "__main__":
    main()
