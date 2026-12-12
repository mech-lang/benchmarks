from contextlib import ExitStack
from itertools import permutations
from hashlib import file_digest
import json
from pathlib import Path
from statistics import geometric_mean, median
from subprocess import PIPE, Popen
import sys


def sha(path):
    with Path(path).open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def recv(worker):
    raw = worker.stdout.readline()
    assert raw, worker.poll()
    return raw.decode().rstrip("\n")


def send(worker, command):
    worker.stdin.write(command.encode())
    worker.stdin.flush()


def save(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


stage, binding_file, candidate_file, out = map(Path, sys.argv[1:5])
focus = set(sys.argv[5:])
binding = json.loads(binding_file.read_text())
candidate = json.loads(candidate_file.read_text())
fixture_file = stage / "fixtures.json"
pins = json.loads((stage / "pinned-peers/pins.json").read_text())
peer = pins["actors"]["libdeflate"]
assert sha(fixture_file) == pins["input_inventory_sha256"]
assert sha(peer["command"][0]) == peer["binary_sha256"]
for selected in (binding, candidate):
    for item in selected.values():
        if isinstance(item, dict):
            assert sha(item["path"]) == item["sha256"]
cases = list(enumerate(json.loads(fixture_file.read_text())))
assert len(cases) == 81 and focus <= {case["name"] for _, case in cases}
if focus:
    cases = [(i, case) for i, case in cases if case["name"] in focus]
oracle_file = stage / "pinned-peers/libdeflate-output-oracle.json"
oracle = {row["case"]: row for row in json.loads(oracle_file.read_text())}
commands = {"archive": [binding["fixture_worker"]["path"], binding_file, fixture_file],
            "candidate": [candidate["fixture_worker"]["path"], candidate_file, fixture_file],
            "libdeflate": peer["command"]}
for _, case in cases:
    assert sha(case["input"]) == case["input_sha256"]
    assert sha(case["expected"]) == case["expected_sha256"]

out.mkdir()
save(out / "pins.json", {
    "archive": binding["archive"]["sha256"],
    "public_worker": binding["fixture_worker"]["sha256"],
    "libdeflate_worker": peer["binary_sha256"],
    "candidate_worker": candidate["fixture_worker"]["sha256"],
    "candidate_archive": candidate["archive"]["sha256"],
    "candidate_program": candidate["replacement_object"]["sha256"],
    "fixture_inventory": sha(fixture_file),
    "libdeflate_oracle": sha(oracle_file),
    "warmup_seconds_per_actor": 0.2,
    "blocks_per_direction": 6,
})

summary = {}
for reverse in (False, True):
    direction = "reverse" if reverse else "forward"
    ratios = {}
    with ExitStack() as stack:
        workers = {}
        for role, command in commands.items():
            log = stack.enter_context((out / f"{direction}-{role}.stderr").open("wb"))
            worker = stack.enter_context(Popen(command, stdin=PIPE, stdout=PIPE, stderr=log))
            assert recv(worker) == "SESSION_READY"
            workers[role] = worker
        log = stack.enter_context((out / f"{direction}.jsonl").open("w"))
        for index, case in reversed(cases) if reverse else cases:
            name = case["name"]
            calls = 64 if case["input_bytes"] <= 1024 else 1
            roles = tuple(workers)
            if bool(index % 2) != reverse:
                roles = roles[::-1]
            orders = list(permutations(roles))
            shift = index % len(orders)
            orders = orders[shift:] + orders[:shift]
            for worker in workers.values():
                send(worker, f"C\t{index}\t{len(orders) * calls}\n")
                assert recv(worker) == f"CASE_READY\t{name}"
            def observe(role, count, kind):
                worker = workers[role]
                send(worker, "N" * count)
                values = []
                for _ in range(count):
                    row = json.loads(recv(worker))
                    assert row["case"] == name and row["seconds"] > 0
                    assert row["warmup"] == (kind == "warmup") and row["profile"] == (kind == "profile")
                    for field in ("independent_inflation", "input_alias_unchanged",
                                  "borrowed_output_alias_unchanged"):
                        assert row[field], (role, name, field)
                    for field in ("input_bytes", "prefix_bytes", "raw_bytes"):
                        assert row[field] == case[field], (role, name, field)
                    if role != "libdeflate":
                        assert row["exact_reference"] and row["capacity"] == case["capacity"]
                    else:
                        assert row["level"] == 12 and row["version"] == "1.26"
                        assert all(row[k] == oracle[name][k] for k in (
                            "output_sha256", "capacity", "matches_reference_bytes"))
                    values.append(row)
                return values

            warmups = {}
            for role in orders[0]:
                send(workers[role], "W")
                tag, fixture, count, seconds = recv(workers[role]).split("\t")
                assert (tag, fixture) == ("WARMUP_DONE", name) and int(count) > 0 and float(seconds) >= 0.2
                warmups[role] = {"calls": int(count), "seconds": float(seconds),
                                 "observation": observe(role, 1, "warmup")[0]}
            blocks = []
            for order in orders:
                rows = {role: observe(role, calls, "timed") for role in order}
                medians = {role: median(row["seconds"] for row in rows[role]) for role in rows}
                blocks.append({"order": order, "observations": rows, "medians": medians})
            checks = {role: observe(role, 1, "profile")[0] for role in roles}
            for worker in workers.values():
                assert recv(worker) == f"CASE_DONE\t{name}"
            ratio = {role: geometric_mean(b["medians"][role] / b["medians"]["libdeflate"] for b in blocks)
                     for role in ("archive", "candidate")}
            record = {"case": name, "calls_per_block": calls, "warmups": warmups,
                      "blocks": blocks, "checks": checks, "ratio": ratio,
                      "median_ns": {role: 1e9 * median(b["medians"][role] for b in blocks) for role in roles}}
            ratios[name] = ratio
            print(json.dumps(record), file=log, flush=True)
        for worker in workers.values():
            send(worker, "Q\n")
            assert worker.wait() == 0
    summary[direction] = ratios
    print(direction, {role: sum(x[role] < 1 for x in ratios.values()) for role in ("archive", "candidate")}, flush=True)

summary["wins_both_directions"] = {
    role: [row["name"] for _, row in cases
           if all(summary[d][row["name"]][role] < 1 for d in ("forward", "reverse"))]
    for role in ("archive", "candidate")
}
save(out / "summary.json", summary)
