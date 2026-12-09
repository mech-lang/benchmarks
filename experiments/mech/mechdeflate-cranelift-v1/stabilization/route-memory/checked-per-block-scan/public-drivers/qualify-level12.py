#!/usr/bin/env python3
"""Run the locked M1 Level 12 crossover against a relocated public archive."""

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import gzip
from hashlib import file_digest, sha256
import json
from math import expm1
import os
from pathlib import Path
import runpy
from statistics import fmean, median
import subprocess
import sys
import zlib

SOURCE = "653597f08f889908c48610e90aa65e94a77847fb34500d0cc3a046f83cd3d299"
HISTORICAL_INPUTS = "0791e55831c3a06f85fa1dcd185854e5fb5a81f276c20a7c3f2e9eda3d6bf8d3"
CORPUS_ORACLE = "84d8c0ecbedee5861b9ae46a77225edacb227de9284853c24f917e0a81d70430"
ROLES = ("F", "archive", "libdeflate")
PAIRS = (("F", "libdeflate"), ("archive", "libdeflate"), ("archive", "F"))


def read(path):
    return json.loads(path.read_text())


def write(path, record):
    with path.open("x") as result:
        json.dump(record, result, indent=2)
        result.write("\n")


def sha(path):
    with path.open("rb") as data:
        return file_digest(data, "sha256").hexdigest()


def checked(path, pin):
    if sha(path) != pin:
        raise ValueError(f"Input digest differs for {path}")
    return path


def now():
    return datetime.now(timezone.utc).isoformat()


def verify_binding(path):
    data = read(path)
    names = ("archive", "fixture_worker", "fixture_link_map", "silesia_worker", "silesia_link_map")
    assert data.keys() == {"symbol", "level", *names}
    assert data["symbol"] == "mechdeflate_invoke_v1" and data["level"] == 12
    for name in names:
        row = data[name]
        checked(Path(row["path"]), row["sha256"])
    archive_name = Path(data["archive"]["path"]).name.encode()
    for name in ("fixture_link_map", "silesia_link_map"):
        link_map = Path(data[name]["path"]).read_bytes()
        assert archive_name in link_map and b"mechdeflate_invoke_v1" in link_map
    return data


def verify_fixtures(stage, previous, prior):
    files = previous["fixture_stage"]
    receipt = read(checked(prior / "fixture-stage.json", files["receipt_sha256"]))
    old_stage = prior / "fixture-stage"
    local = read(stage / "fixtures.json")
    original = read(checked(old_stage / "fixtures.json", receipt["files"]["fixtures.json"]["sha256"]))
    assert len(local) == len(original) == 81
    records = {}
    for i, (case, frozen) in enumerate(zip(local, original, strict=True)):
        fields = {"input", "prefix", "expected"}
        assert {k: v for k, v in case.items() if k not in fields} == {
            k: v for k, v in frozen.items() if k not in fields
        }
        sealed = {}
        for field in sorted(fields):
            name = f"fixtures/{i}/{field}"
            path = stage / name
            assert Path(case[field]) == path and not path.is_symlink()
            pin = receipt["files"][name]
            checked(path, pin["sha256"])
            assert path.stat().st_size == pin["bytes"]
            sealed[field] = pin
        prefix, expected = Path(case["prefix"]).read_bytes(), Path(case["expected"]).read_bytes()
        raw = Path(case["input"]).read_bytes()
        assert len(prefix) == case["prefix_bytes"] <= case["capacity"]
        assert len(raw) == case["input_bytes"] and expected.startswith(prefix)
        suffix = expected[len(prefix):]
        assert len(suffix) == case["raw_bytes"]
        inflate = zlib.decompressobj(-15)
        assert inflate.decompress(suffix) + inflate.flush() == raw
        assert inflate.eof and not inflate.unused_data and not inflate.unconsumed_tail
        records[case["name"]] = {**sealed, "capacity": case["capacity"],
                                 "suffix_sha256": sha256(suffix).hexdigest()}
    assert len(records) == 81

    pin = receipt["files"]["pinned-peers/libdeflate-output-oracle.json"]
    oracle = checked(stage / "pinned-peers/libdeflate-output-oracle.json", pin["sha256"])
    pins = read(stage / "pinned-peers/pins.json")
    old_pins = read(checked(old_stage / "pinned-peers/pins.json",
                            receipt["files"]["pinned-peers/pins.json"]["sha256"]))
    assert pins["level"] == 12 and pins["input_inventory_sha256"] == sha(stage / "fixtures.json")
    assert pins["actors"].keys() == old_pins["actors"].keys()
    for role, row in pins["actors"].items():
        frozen = old_pins["actors"][role]
        assert {k: v for k, v in row.items() if k != "command"} == {
            k: v for k, v in frozen.items() if k != "command"
        }
        *command, inventory = map(Path, row["command"])
        assert inventory == stage / "fixtures.json"
        checked(command[0], row["binary_sha256"])
        if len(command) == 2:
            checked(command[1], row["metadata_sha256"])
    assert pins["actors"]["libdeflate"]["binary_sha256"] == previous["libdeflate"]["fixtures"]["binary_sha256"]
    controller = checked(stage / "controller.py", receipt["files"]["controller.py"]["sha256"])
    return records, controller, sha(oracle), pins


def historical(prior, corpus):
    source = read(checked(prior / "inputs.json", HISTORICAL_INPUTS))
    base = next(path for path in prior.parents if path.name == "mechdeflate-cranelift-v1")
    tools = source["timing_helper_hashes"]
    package = base.parent / "mechdeflate-silesia-v1"
    for name, pin in tools.items():
        checked((package if name == "silesia_compare.py" else base) / name, pin)
    sys.path.insert(0, str(base))
    from campaign_stats import balanced_cycles, paired_log
    from compare_rebuilt import bind, campaign_host
    from replay import fixture_campaign_controller
    from verify import crossover_plan, verify_leg_order

    host = campaign_host()
    assert host["qualification_host"] == "M1" and host["model"] == source["host"]["model"]
    frozen = source["actor_bindings"]["candidate"]
    control = bind(frozen["label"], Path(frozen["build_directory"]), Path(frozen["recipe"]))
    assert control == frozen and control["source_sha256"] == SOURCE

    corpus_pin = source["silesia_corpus_sha256"]
    corpus_manifest = checked(package / "corpus.json", corpus_pin)
    if (corpus / "corpus.json").is_file():
        checked(corpus / "corpus.json", corpus_pin)
    files = read(corpus_manifest)["files"]
    assert len(files) == 12
    for name, pin in files.items():
        assert Path(name).name == name
        path = checked(corpus / name, pin["sha256"])
        assert path.stat().st_size == pin["bytes"]
    oracle = read(checked(package / "complete.json", CORPUS_ORACLE))["independent_inflation"]
    silesia = runpy.run_path(str(package / "silesia_compare.py"))
    hashes = {**tools, "campaign_stats.py": sha(base / "campaign_stats.py")}
    return (source, host, control, files, oracle, silesia, hashes, balanced_cycles,
            paired_log, fixture_campaign_controller, crossover_plan, verify_leg_order)


def controller_program(raw, stage, archive_role, smoke):
    def replace(anchor, replacement):
        nonlocal raw
        if raw.count(anchor) != 1:
            raise ValueError(f"Recorded fixture controller anchor changed: {anchor}")
        raw = raw.replace(anchor, replacement)

    replace("ROOT = Path(__file__).resolve().parent", f"ROOT = Path({str(stage)!r})")
    legacy = "    assert (out/(actor+'.stderr')).read_text().endswith('CLEANUP private_payload_bytes=0 live_owner_records=0\\n')"
    replace(legacy, "    ending = ('CLEANUP public_result_and_context_released=1\\n' "
            f"if actor == {archive_role!r} else 'CLEANUP private_payload_bytes=0 live_owner_records=0\\n')\n"
            "    assert (out/(actor+'.stderr')).read_text().endswith(ending)")
    if smoke:
        line, = [line for line in raw.splitlines() if line.startswith("selected = ")]
        replace(line, "selected = {'seven-stored-prefix'}")
    return raw


def silesia_protocol(silesia, public_worker):
    # Scope the explicit level to the public worker. Retain the recorded
    # verification, warmup and all-permutations subprocess protocol.
    def environment(command, kw):
        if Path(command[0]).resolve() == public_worker:
            kw["env"] = {**os.environ, "MECHDEFLATE_LEVEL": "12"}
        return kw

    verify, sample = silesia["verify"], silesia["balanced_samples"]
    verify.__globals__["check_output"] = lambda command, **kw: subprocess.check_output(command, **environment(command, kw))
    sample.__globals__["Popen"] = lambda command, **kw: subprocess.Popen(command, **environment(command, kw))
    return verify, sample


def fixture_leg(out, stage, direction, smoke, workers, raw_controller, pair, fixture_pins, balanced, log_ratio):
    archive_slot = next(slot for slot, role in pair.items() if role == "archive")
    names = {"control": "mech-control", "candidate": "mech-experiment"}
    script = out / "controller.py"
    script.write_text(controller_program(raw_controller, stage, names[archive_slot], smoke))
    packet = out / "fixtures"
    command = [sys.executable, "-B", str(script), str(packet)]
    command.extend(str(workers[pair[slot]]) for slot in names)
    if direction == "reverse":
        command.append(direction)
    write(out / "fixture-command.json", {"command": command, "sha256": sha(script)})
    with (out / "fixtures.log").open("x") as log:
        subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
    completed = read(packet / "complete.json")
    assert completed["cases"] == (1 if smoke else 81)
    assert completed["balanced_blocks_per_case"] == 48
    assert completed["timed_calls"] == (512 * 48 * 4 if smoke else 491328)
    pins = read(packet / "pins.json")["actors"]
    assert all(pins[name] == pin for name, pin in fixture_pins["actors"].items())
    for slot, name in names.items():
        assert Path(pins[name]["command"][0]).resolve() == (workers[pair[slot]] / "mech-worker").resolve()
        assert pins[name]["binary_sha256"] == sha(workers[pair[slot]] / "mech-worker")

    actors = tuple(read(packet / "worker-startup.json"))
    index = {role: names[slot] for slot, role in pair.items()} | {"libdeflate": "libdeflate"}
    rows = {}
    for case in read(packet / "summary.json"):
        name = case["case"]
        blocks = json.loads(gzip.decompress((packet / name / "observations.json.gz").read_bytes()))
        balanced(blocks, actors, 2)
        assert set(read(packet / name / "warmups.json")) == set(actors)
        rows[name] = score(blocks, "means", index, log_ratio,
                           {role: case["median_seconds"][index[role]] * 1e9 for role in ROLES})
    return rows


def score(blocks, field, index, log_ratio, durations):
    return {
        "ns": durations,
        "logs": {f"{left}/{right}": fmean(log_ratio(block[field][index[left]], block[field][index[right]])
                                        for block in blocks) for left, right in PAIRS},
    }


def silesia_leg(out, corpus, direction, pair, inputs, oracle, workers, verify, sample, balanced, log_ratio, smoke):
    slots = {slot: workers[role] for slot, role in pair.items()} | {"libdeflate": workers["libdeflate"]}
    index = {role: slot for slot, role in pair.items()} | {"libdeflate": "libdeflate"}
    order = tuple(slots)
    cases = ("xml",) if smoke else tuple(inputs)
    if direction == "reverse":
        order, cases = order[::-1], cases[::-1]
    write(out / "silesia-binding.json", {"slots": slots, "order": order})
    verified = {name: verify(corpus / name, inputs[name], slots, order) for name in cases}
    for name, results in verified.items():
        assert results == dict.fromkeys(order, oracle[name]["libdeflate"]), (name, results)
    write(out / "independent-inflation.json", verified)
    scores = {}
    raw = out / "silesia-observations"
    raw.mkdir()
    for name in cases:
        blocks, warmups = sample(name, corpus / name, slots, verified[name], order, 1)
        balanced(blocks, order, 1)
        assert tuple(warmups) == order and all(value > 0 for value in warmups.values())
        write(raw / f"{name}.json", {"blocks": blocks, "warmup_ns": warmups})
        scores[name] = score(blocks, "ns", index, log_ratio, {
            role: median(block["ns"][index[role]] for block in blocks) for role in ROLES
        })
    return scores


def combine(sets):
    combined = {}
    for case in sets[0]:
        entries = [rows[case] for rows in sets]
        ratios = {key: fmean(row["logs"][key] for row in entries) for key in entries[0]["logs"]}
        combined[case] = {
            "absolute_ns": {role: median(row["ns"][role] for row in entries) for role in ROLES},
            "change_percent": {key: 100 * expm1(value) for key, value in ratios.items()},
        }
    return combined


def summarize(legs, smoke):
    groups = defaultdict(list)
    unfavorable = []
    for row in legs:
        session, direction = row["session"], row["order"]
        for suite, cases in row["cases"].items():
            for axis in ((session, direction), (session, "both"), ("pooled", direction), ("pooled", "both")):
                groups[suite, *axis].append(cases)
            for name, case in cases.items():
                for actor in ROLES[:2]:
                    ratio = case["logs"][f"{actor}/libdeflate"]
                    if ratio >= 0:
                        unfavorable.append({"session": session, "order": direction, "leg": row["leg"],
                                            "suite": suite, "case": name, "actor": actor,
                                            "change_percent": 100 * expm1(ratio),
                                            "absolute_ns": case["ns"]})
    results, flags = defaultdict(dict), defaultdict(dict)
    passed = not smoke
    for (suite, session, direction), legs in groups.items():
        cases = combine(legs)
        metrics = {}
        for comparison in next(iter(cases.values()))["change_percent"]:
            percentages = [case["change_percent"][comparison] for case in cases.values()]
            wins, losses = sum(x < 0 for x in percentages), sum(x > 0 for x in percentages)
            logs = [case["logs"][comparison] for leg in legs for case in leg.values()]
            metrics[comparison] = {"wins": wins, "losses": losses,
                                   "ties": len(percentages) - wins - losses,
                                   "geomean_change_percent": 100 * expm1(fmean(logs))}
        if session != "pooled" and direction != "both":
            passed &= metrics["archive/libdeflate"]["wins"] == len(cases)
        results[suite].setdefault(session, {})[direction] = {
            "comparisons": metrics, "cases": cases,
            "sum_of_case_medians_ns": {role: sum(case["absolute_ns"][role] for case in cases.values())
                                      for role in ROLES},
        }
    for suite, sessions in results.items():
        pooled = sessions["pooled"]["both"]["cases"]
        groups = [group["cases"] for session, orders in sessions.items() if session != "pooled"
                  for direction, group in orders.items() if direction != "both"]
        for key in next(iter(pooled.values()))["change_percent"]:
            flagged = []
            for name, row in pooled.items():
                observed = [group[name]["change_percent"][key] for group in groups]
                margin = row["change_percent"][key]
                if abs(margin) <= 1 or min(observed) < 0 < max(observed) or margin >= 0:
                    flagged.append({"case": name, "pooled_percent": margin,
                                    "min_session_order_percent": min(observed),
                                    "max_session_order_percent": max(observed)})
            flags[suite][key] = flagged
    return {"scope": "smoke" if smoke else "three M1 crossover sessions",
            "performance_passed": passed, "results": results, "close_inconsistent_or_losing": flags,
            "individual_leg_losses_and_ties": unfavorable}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binding", "fixture-stage", "prior-campaign", "corpus", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Use the recorded protocol with assertions enabled")
    binding_path, stage, prior, corpus = (path.resolve(strict=True) for path in
                                          (args.binding, args.fixture_stage, args.prior_campaign, args.corpus))
    binding = verify_binding(binding_path)
    (previous, host, control, inputs, oracle, silesia, helpers, balanced, log_ratio,
     fixture_controller, crossover_plan, verify_legs) = historical(prior, corpus)
    records, controller, fixture_oracle, fixture_pins = verify_fixtures(stage, previous, prior)
    source = fixture_controller(controller.read_text(), 2)
    expected_controller = read(prior / "fixture-stage.json")["files"]["campaign-controller.py"]["sha256"]
    assert sha256(source.encode()).hexdigest() == expected_controller

    output = args.output.resolve()
    output.mkdir()
    archive_worker = output / "archive-fixture"
    archive_worker.mkdir()
    (archive_worker / "mech-worker").symlink_to(Path(binding["fixture_worker"]["path"]).resolve(strict=True))
    (archive_worker / "metadata.json").symlink_to(binding_path)
    fixture_workers = {"F": Path(control["81"]["path"]).parent, "archive": archive_worker}
    peer = {k: previous["libdeflate"]["silesia"][k] for k in ("path", "sha256")}
    checked(Path(peer["path"]), peer["sha256"])
    workers = {"F": control["silesia"], "archive": binding["silesia_worker"], "libdeflate": peer}
    verify, sample = silesia_protocol(silesia, Path(workers["archive"]["path"]).resolve())
    plan = {f"session-{n}": list(crossover_plan(("previous",), n, False)) for n in range(1, 4)}
    assert plan == previous["schedule"]
    if args.smoke:
        plan = {"session-1": plan["session-1"][:1]}
    write(output / "inputs.json", {
        "archive_binding": binding, "archive_binding_sha256": sha(binding_path),
        "recorded_inputs_sha256": HISTORICAL_INPUTS, "control": control, "tools": helpers,
        "collector_sha256": sha(Path(__file__)), "controller_base_sha256": expected_controller,
        "fixture_stage": str(stage), "fixture_cases": records, "fixture_oracle_sha256": fixture_oracle,
        "fixture_peers": fixture_pins, "silesia_actors": workers, "silesia_inputs": inputs,
        "silesia_oracle_sha256": CORPUS_ORACLE, "corpus": str(corpus),
        "schedule": plan, "host": host, "smoke": args.smoke,
    })

    observations = []
    for session, steps in plan.items():
        session_path = output / session
        session_path.mkdir()
        start = now()
        completed = []
        for step in steps:
            direction = step["order"]
            run = session_path / f"{direction}-{step['leg']}"
            run.mkdir()
            pair = {slot: ("F" if role == "previous" else "archive") for slot, role in step["slots"].items()}
            leg = {**step, "start_utc": now()}
            write(run / "started.json", {**leg, "actor_roles": pair})
            assert verify_binding(binding_path) == binding
            for worker in workers.values():
                checked(Path(worker["path"]), worker["sha256"])
            checked(Path(control["81"]["path"]), control["81"]["sha256"])
            fixtures = fixture_leg(run, stage, direction, args.smoke, fixture_workers,
                                   source, pair, fixture_pins, balanced, log_ratio)
            suite = silesia_leg(run, corpus, direction, pair, inputs, oracle, workers,
                                verify, sample, balanced, log_ratio, args.smoke)
            completed.append({**leg, "end_utc": now()})
            record = {**completed[-1], "session": session, "actor_roles": pair,
                      "cases": {"fixtures": fixtures, "silesia": suite}}
            write(run / "completed.json", record)
            observations.append(record)
        verify_legs(steps, completed, start, now())
    assert verify_binding(binding_path) == binding
    write(output / "summary.json", summarize(observations, args.smoke) |
          {"inputs_sha256": sha(output / "inputs.json")})


if __name__ == "__main__":
    main()
