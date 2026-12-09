"""Confirm level 6 wins using exact confidence intervals across paired sessions."""

from argparse import ArgumentParser
import gzip
from hashlib import file_digest
import json
from math import comb
import os
from pathlib import Path
import platform
from runpy import run_path
from statistics import geometric_mean, mean, median
from time import perf_counter, time


SESSIONS = 21
CYCLES = 1
ORDERS = ("forward", "reverse")
SUITES = ("fixtures", "silesia")
CORPUS_PIN = "43a4bd756c15eb336f7adba9d0b3a3764efbc8d3cd6ab91d505f3827a03aad67"


def dump(path, data):
    temporary = path.with_suffix(".partial")
    temporary.write_text(json.dumps(data, indent=2) + "\n")
    temporary.replace(path)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rank(n, comparisons):
    # A two-sided interval uses binomial tail mass on both ends. Bonferroni
    # bounds the chance that any interval misses its population median.
    tail = 0
    for index in range(n // 2):
        tail += comb(n, index)
        if 40 * comparisons * tail > 2 ** n:
            assert index > 0
            return index
    raise AssertionError("Invalid confidence interval")


def score(data, r):
    ordered = sorted(data)
    return [ordered[r - 1], ordered[-r]]


def summarize(out, verified, completed):
    assert len(completed) == SESSIONS
    comparisons = len(ORDERS) * sum(len(verified[s]) for s in SUITES)
    cutoff = rank(SESSIONS, comparisons)
    ordinary = rank(SESSIONS, 1)
    joint_coverage = 1 - comparisons * 2 * sum(comb(SESSIONS, j) for j in range(cutoff)) / 2 ** SESSIONS
    results = {}
    for suite in SUITES:
        cases = {}
        for name, streams in verified[suite].items():
            trials = {order: [s[suite][order][name] for s in completed] for order in ORDERS}
            ratios = {order: [t["paired_time_over_libdeflate"]["mech"] for t in trials[order]] for order in ORDERS}
            orders = {}
            for order, values in ratios.items():
                times = {actor: median(t["median_ns_per_call"][actor] for t in trials[order])
                         for actor in ("mech", "libdeflate")}
                orders[order] = {
                    "median_time_over_libdeflate": median(values),
                    "median_ns_per_call": times,
                    "confidence_95": score(values, ordinary),
                    "confidence_95_simultaneous": score(values, cutoff),
                    "session_wins": sum(value < 1 for value in values),
                }
            cases[name] = {
                "point_win_both": all(orders[order]["median_time_over_libdeflate"] < 1 for order in ORDERS),
                "individual_95_both": all(orders[order]["confidence_95"][1] < 1 for order in ORDERS),
                "simultaneous_95_both": all(orders[order]["confidence_95_simultaneous"][1] < 1 for order in ORDERS),
                "pooled_median_time_over_libdeflate": median(geometric_mean(pair) for pair in zip(*(ratios[d] for d in ORDERS))),
                "streams": streams,
                "orders": orders,
            }
        counts = {key: sum(case[key] for case in cases.values())
                  for key in ("point_win_both", "individual_95_both", "simultaneous_95_both")}
        times = {actor: mean(sum(row["orders"][order]["median_ns_per_call"][actor] for row in cases.values())
                             for order in ORDERS) / 1e9 for actor in ("mech", "libdeflate")}
        results[suite] = {
            "counts": counts, "seconds": times, "time_over_libdeflate": times["mech"] / times["libdeflate"],
            "stream_identical": sum(c["mech"] == c["libdeflate"] for c in verified[suite].values()),
            "stream_smaller": sum(c["mech"]["bytes"] < c["libdeflate"]["bytes"] for c in verified[suite].values()),
            "stream_bytes": {actor: sum(c[actor]["bytes"] for c in verified[suite].values())
                             for actor in ("mech", "libdeflate")},
            "cases": cases,
        }
    report = {
        "sessions": len(completed), "comparisons": comparisons,
        "individual_rank": ordinary, "simultaneous_rank": cutoff,
        "simultaneous_coverage_lower_bound": joint_coverage,
        "results": results,
    }
    dump(out / "summary.json", report)
    print({name: value["counts"] for name, value in results.items()}, flush=True)


def public_files(binding, actors, here):
    entries = json.loads(binding.read_bytes())
    if entries.keys() != {"archive", "actor", "link_map"}:
        raise SystemExit("Public binding must pin its archive, actor and link map")
    paths = {role: Path(entry["path"]).resolve() for role, entry in entries.items()}
    if paths["actor"] != actors["mech"]:
        raise SystemExit("Public binding points to a different Mech actor")
    for role, path in paths.items():
        if digest(path) != entries[role]["sha256"]:
            raise SystemExit(f"Public binding {role} digest differs")
    pins = json.loads((here.parents[3] / "final-parallel/pins.json").read_bytes())
    if digest(actors["libdeflate"]) != pins["file_sha256"]["actors/libdeflate"]:
        raise SystemExit("Level 6 libdeflate actor digest differs")
    return {"archive": paths["archive"], "actor_link_map": paths["link_map"], "actor_binding": binding}


def main():
    cli = ArgumentParser(description=__doc__)
    for name in ("harness", "fixture_index", "corpus", "mech", "libdeflate", "output"):
        cli.add_argument(name, type=Path)
    cli.add_argument("--public-binding", type=Path,
                     help="Level 6 archive and actor digests produced by public-drivers/link.sh")
    cli.add_argument("--smoke", action="store_true",
                     help="Verify and exercise one prefixed fixture and one Silesia file")
    args = cli.parse_args()
    if args.smoke and args.public_binding is None:
        cli.error("--smoke requires --public-binding")
    here = Path(__file__).resolve().parent
    assert not any(key.startswith("MECH_PROBE_") for key in os.environ)
    harness = run_path(str(args.harness))
    measure, verify = (harness[key] for key in ("measure", "verify"))
    out = args.output
    out.mkdir()
    prefix = (out / "empty-prefix").resolve()
    prefix.write_bytes(b"")
    corpus = args.corpus / "corpus.json"
    assert digest(corpus) == CORPUS_PIN
    fixtures = json.loads(args.fixture_index.read_bytes())
    silesia = [
        {"name": name, "input": str((args.corpus / name).resolve()), "prefix": str(prefix),
         "prefix_bytes": 0, "capacity": 0, "input_bytes": spec["bytes"], "input_sha256": spec["sha256"]}
        for name, spec in json.loads(corpus.read_bytes())["files"].items()
    ]
    inventory = {"fixtures": fixtures, "silesia": silesia}
    assert len({row["name"] for row in fixtures}) == len(fixtures) == 81
    assert len(silesia) == 12
    actors = {"mech": args.mech.resolve(), "libdeflate": args.libdeflate.resolve()}
    files = {**actors, "harness": args.harness, "fixture_inventory": args.fixture_index,
             "corpus_manifest": corpus}
    if args.public_binding:
        files.update(public_files(args.public_binding, actors, here))
        historical_plan = json.loads((here / "plan.json").read_bytes())
        if digest(args.harness) != historical_plan["file_sha256"]["harness"]:
            raise SystemExit("Historical Level 6 timing harness digest differs")
        files["frozen_streams"] = here / "verified.json"
        frozen = json.loads(files["frozen_streams"].read_bytes())
        final = here.parents[3] / "final-parallel"
        index = final / "fixture-index.json"
        pins = json.loads((final / "pins.json").read_bytes())
        if digest(index) != pins["fixture_index_sha256"]:
            raise SystemExit("Frozen Level 6 fixture index digest differs")
        recorded = json.loads(index.read_bytes())
        fields = ("name", "input_bytes", "input_sha256", "prefix_bytes", "capacity")
        if [tuple(case[key] for key in fields) for case in fixtures] != [
            tuple(case[key] for key in fields) for case in recorded
        ]:
            raise SystemExit("Level 6 fixture order, inputs, prefix lengths or capacities differ")
        for case, reference in zip(fixtures, recorded, strict=True):
            if digest(Path(case["prefix"])) != pins["file_sha256"][f"inputs/{reference['prefix']}"]:
                raise SystemExit(f"{case['name']}: frozen Level 6 prefix digest differs")
    else:
        for name in ("libprobe_fixture.dylib", "libfrozen_fixture.dylib"):
            files[name] = actors["mech"].parent / name
    if args.smoke:
        inventory = {
            "fixtures": [next(case for case in fixtures if case["prefix_bytes"] > 0)],
            "silesia": [next(case for case in silesia if case["name"] == "xml")],
        }
    schedule = [
        {"session": index + 1, "suites": SUITES[::1 - 2 * (index & 1)],
         "orders": ORDERS[::1 - 2 * ((index >> 1) & 1)], "reverse_slots": bool((index >> 2) & 1)}
        for index in range(SESSIONS)
    ]
    pins = {
        "level": 6, "platform": platform.platform(), "sessions": 0 if args.smoke else SESSIONS,
        "cycles": CYCLES, "schedule": [] if args.smoke else schedule,
        "file_sha256": {name: digest(file) for name, file in files.items()},
        "procedure": "Exact two-sided sign intervals for session medians of paired ratios with Bonferroni over 93 cases in two traversals.",
    }
    dump(out / "plan.json", pins)

    verified = {suite: {case["name"]: verify(case, actors) for case in cases} for suite, cases in inventory.items()}
    if args.public_binding:
        for suite, cases in verified.items():
            for name, actual in cases.items():
                if actual != frozen[suite][name]:
                    raise SystemExit(f"{suite}/{name}: raw-inflated stream differs from the frozen Level 6 digest")
    else:
        fixture_streams = verified["fixtures"].values()
        assert sum(row["mech"] == row["libdeflate"] for row in fixture_streams) == 74
        assert sum(row["mech"]["bytes"] < row["libdeflate"]["bytes"] for row in fixture_streams) == 7
        assert all(row["mech"] == row["libdeflate"] for row in verified["silesia"].values())
    dump(out / "verified.json", verified)
    print(f"Verified {len(inventory['fixtures'])} fixtures and {len(inventory['silesia'])} Silesia files", flush=True)
    if args.smoke:
        observations = {}
        for suite, [case] in inventory.items():
            name = case["name"]
            observations[suite] = {"case": name, "observation":
                measure(0, case, actors, verified[suite][name], "forward", CYCLES)}
        assert {name: digest(file) for name, file in files.items()} == pins["file_sha256"]
        dump(out / "smoke.json", observations)
        return

    completed = []
    for run in schedule:
        start = time()
        counter = perf_counter()
        slots = dict(reversed(actors.items())) if run["reverse_slots"] else actors
        session = {}
        with gzip.open(out / f"session-{run['session']:02}.jsonl.gz", "wt") as stream:
            print(json.dumps({"schedule": run, "start_epoch": start, "start_load": os.getloadavg()}), file=stream)
            for suite in run["suites"]:
                session[suite] = {}
                cases = list(enumerate(inventory[suite]))
                for direction in run["orders"]:
                    flow = cases if direction == "forward" else reversed(cases)
                    results = session[suite][direction] = {}
                    for index, case in flow:
                        name = case["name"]
                        row = measure(index, case, slots, verified[suite][name], direction, CYCLES)
                        results[name] = row
                        print(json.dumps({"suite": suite, "order": direction, "case": name, "row": row}), file=stream)
            print(json.dumps({"elapsed_seconds": perf_counter() - counter, "end_load": os.getloadavg()}), file=stream)
        completed.append(session)
        losses = {
            suite: sum(row["paired_time_over_libdeflate"]["mech"] >= 1
                       for direction in ORDERS for row in session[suite][direction].values())
            for suite in SUITES
        }
        print(f"Session {run['session']}/{SESSIONS} in {perf_counter() - counter:.1f} s. Nonwinning case-orders {losses}", flush=True)
    assert {name: digest(file) for name, file in files.items()} == pins["file_sha256"]
    summarize(out, verified, completed)


if __name__ == "__main__":
    main()
