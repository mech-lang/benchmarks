"""Resolve one inconclusive case using the unused simultaneous error budget."""

from argparse import ArgumentParser
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from math import comb, isclose
import os
from pathlib import Path
from runpy import run_path
from secrets import randbits
from statistics import geometric_mean, median
from time import sleep, time


CASE = "prefix-natural-8192"
ORDER = "forward"
SESSIONS = 64
RECOVERY_PAUSE = 1.25


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def save(directory, name, data):
    (directory / name).write_text(json.dumps(data, indent=2) + "\n")


def error(n, r):
    return Fraction(2 * sum(comb(n, k) for k in range(r)), 2 ** n)


def plan_interval(prior):
    first = read(prior / "summary.json")
    unresolved = [
        (suite, case, order)
        for suite, result in first["results"].items()
        for case, row in result["cases"].items()
        for order, stats in row["orders"].items()
        if stats["confidence_95_simultaneous"][1] >= 1
    ]
    assert unresolved == [("fixtures", CASE, ORDER)]
    original = first["comparisons"] * error(first["sessions"], first["simultaneous_rank"])
    remaining = Fraction(1, 20) - original
    rank = max(r for r in range(1, SESSIONS // 2) if error(SESSIONS, r) <= remaining)
    follow_up = error(SESSIONS, rank)
    return {
        "case": CASE, "traversal": ORDER, "sessions": SESSIONS, "rank": rank,
        "first_stage_error_upper_bound": str(original),
        "follow_up_error_upper_bound": str(follow_up),
        "combined_noncoverage_upper_bound": str(original + follow_up),
        "combined_coverage_lower_bound": float(1 - original - follow_up),
        "first_stage_summary_sha256": digest(prior / "summary.json"),
        "first_stage_observations_sha256": digest(prior / "sessions.tar.gz"),
    }


def analyze(prior, out):
    plan = read(out / "plan.json")
    for field, value in plan_interval(prior).items():
        assert plan[field] == value
    candidates = []
    actor_orders = {("mech", "libdeflate"), ("libdeflate", "mech")}
    with gzip.open(out / "measurements.jsonl.gz", "rt") as stream:
        sessions = [json.loads(line) for line in stream]
    assert len(sessions) == len(plan["schedule"]) == SESSIONS
    for sample, expected in zip(sessions, plan["schedule"], strict=True):
        assert sample["schedule"] == expected
        assert list(sample["fixtures"]) == plan["fixture_order"]
        for row in sample["fixtures"].values():
            blocks = row["blocks"]
            assert len(blocks) == 2 and {tuple(b["order"]) for b in blocks} == actor_orders
            ratio = geometric_mean(block["ns"]["mech"] / block["ns"]["libdeflate"] for block in blocks)
            assert isclose(ratio, row["paired_time_over_libdeflate"]["mech"], rel_tol=1e-15)
        candidates.append(sample["fixtures"][CASE])
    ratios = sorted(row["paired_time_over_libdeflate"]["mech"] for row in candidates)
    rank = plan["rank"]
    interval = [ratios[rank - 1], ratios[-rank]]
    first = read(prior / "summary.json")
    counts = {suite: values["counts"]["simultaneous_95_both"] for suite, values in first["results"].items()}
    if interval[1] < 1:
        counts["fixtures"] += 1
    result = {
        "original_simultaneous_interval": first["results"]["fixtures"]["cases"][CASE]["orders"][ORDER]["confidence_95_simultaneous"],
        "follow_up_interval": interval,
        "median_time_over_libdeflate": median(ratios),
        "median_ns_per_call": {
            actor: median(row["median_ns_per_call"][actor] for row in candidates) for actor in ("mech", "libdeflate")
        },
        "sample_wins": sum(ratio < 1 for ratio in ratios),
        "simultaneous_counts": counts,
        "combined_coverage_lower_bound": plan["combined_coverage_lower_bound"],
        "measurements_sha256": digest(out / "measurements.jsonl.gz"),
    }
    save(out, "summary.json", result)
    print(result, flush=True)


def measure(args):
    assert not any(key.startswith("MECH_PROBE_") for key in os.environ)
    original = read(args.prior / "plan.json")
    assert original["cycles"] == 1
    workers = {actor: getattr(args, actor).resolve() for actor in ("mech", "libdeflate")}
    libraries = (workers["mech"].parent / name for name in ("libprobe_fixture.dylib", "libfrozen_fixture.dylib"))
    inputs = {**workers, **{path.name: path for path in libraries},
              "harness": args.harness, "fixture_inventory": args.fixture_index}
    assert all(digest(path) == original["file_sha256"][name] for name, path in inputs.items())
    cases = read(args.fixture_index)
    golden = read(args.prior / "verified.json")["fixtures"]
    assert len(cases) == len(golden) == 81 and set(golden) == {case["name"] for case in cases}
    schedule = [{"session": i + 1, "mech_first_name": bool(randbits(1))} for i in range(SESSIONS)]
    plan = {
        **plan_interval(args.prior), "schedule": schedule, "fixture_order": [case["name"] for case in cases],
        "cycles": original["cycles"], "pause_seconds": RECOVERY_PAUSE,
        "file_sha256": {name: digest(path) for name, path in inputs.items()},
    }
    out = args.output
    out.mkdir()
    save(out, "plan.json", plan)
    print(f"Fixed {SESSIONS}-session plan, SHA-256 {digest(out / 'plan.json')}", flush=True)

    harness = run_path(str(args.harness))
    verified = {case["name"]: harness["verify"](case, workers) for case in cases}
    assert verified == golden
    save(out, "verified.json", verified)
    with gzip.open(out / "measurements.jsonl.gz", "wt") as stream:
        for trial in schedule:
            started = time()
            load = os.getloadavg()
            slots = workers if trial["mech_first_name"] else dict(reversed(workers.items()))
            observations = {
                case["name"]: harness["measure"](i, case, slots, verified[case["name"]], ORDER, original["cycles"])
                for i, case in enumerate(cases)
            }
            elapsed = time() - started
            print(json.dumps({"schedule": trial, "start_time": started, "load": load,
                              "elapsed_seconds": elapsed, "fixtures": observations}), file=stream)
            stream.flush()
            if trial["session"] % 8 == 0:
                print(f"Completed {trial['session']}/{SESSIONS} fixture traversals", flush=True)
            if trial["session"] < SESSIONS:
                sleep(RECOVERY_PAUSE)
    assert all(digest(path) == original["file_sha256"][name] for name, path in inputs.items())


def main():
    cli = ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="action", required=True)
    run = sub.add_parser("measure")
    audit = sub.add_parser("analyze")
    for parser, names in (
        (run, ("prior", "harness", "fixture_index", "mech", "libdeflate", "output")),
        (audit, ("prior", "output")),
    ):
        for name in names:
            parser.add_argument(name, type=Path)
    args = cli.parse_args()
    if args.action == "measure":
        measure(args)
    analyze(args.prior, args.output)


if __name__ == "__main__":
    main()
