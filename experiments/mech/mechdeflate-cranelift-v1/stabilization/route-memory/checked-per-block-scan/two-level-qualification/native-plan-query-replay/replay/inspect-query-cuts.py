
from collections import Counter
from pathlib import Path
import json
import sys

# This inventory locates compact query regions for diagnostic emission.
# Production authorization comes from the compiler's typed facts.
plan_file, admission_file, output = map(Path, sys.argv[1:])
plan = json.loads(plan_file.read_bytes())
coverage = json.loads(admission_file.read_bytes())[
    "checked_admission_inventory"]["nested_byte_tables"]["writer_action_coverage"]
blocks = plan["blocks"]
loops = plan["iterations"]
routes = [
    (int(seek), row["Ok"]) for seek, row in coverage["sliding_seeks"].items()
    if row["Ok"]["reserve"] == 258
]

def action(site, name):
    return blocks[site]["action"].get(name, {})

def term(site):
    return blocks[site]["terminator"]

def successor(site):
    return term(site).get("Scalar", {}).get("Jump")

def next_sites(site):
    t = term(site)
    if "TailHeader" in t:
        return [t["TailHeader"]["body"]]
    scalar = t["Scalar"]
    if scalar in ("Reject", "IntegrityFailure"):
        return []
    if "Jump" in scalar:
        return [scalar["Jump"]]
    for arm in ("Branch", "LiteralBranch"):
        if arm in scalar:
            return [scalar[arm]["yes"], scalar[arm]["no"]]
    raise AssertionError((site, t))

def copies(scope, output):
    return [
        site for site, block in enumerate(blocks)
        if block["iteration"] == scope
        and action(site, "Scalar") not in ("None", {})
        and action(site, "Scalar").get("Copy", {}).get("output") == output
    ]

def boundary(scope, word):
    incoming = copies(scope, word)
    assert len(incoming) == 2
    [exit_site] = set(successor(site) for site in incoming)
    return exit_site, incoming

def fields(scope, fields):
    tail = loops[scope]["Tail"]
    values = {}
    at = tail["body"]
    while True:
        a = action(at, "Structural")
        if a and a["source"] == tail["carrier"]:
            [step] = a["path"]
            values[step["TupleItem"]["ordinal"]] = a["output"]
        elif action(at, "Scalar") != "None":
            break
        at = successor(at)
        assert at is not None
    return [values[f] for f in fields], at

def true_edge(scope, condition):
    [matched] = [
        block["terminator"]["Scalar"]["LiteralBranch"] for block in blocks
        if block["iteration"] == scope
        and isinstance(block["terminator"].get("Scalar"), dict)
        and block["terminator"]["Scalar"].get("LiteralBranch", {}).get("left") == condition
        and const.get(block["terminator"]["Scalar"]["LiteralBranch"]["right"]) == {"Bool": True}
    ]
    return matched["yes"]

def pure_region(start, stop):
    pending = [start]
    visited = set()
    kinds = Counter()
    rejected = 0
    while pending:
        site = pending.pop()
        if site == stop or site in visited:
            continue
        visited.add(site)
        a = blocks[site]["action"]
        [kind] = a
        if kind == "LibraryCall":
            leaf = a[kind]["template"]["selected"]["Lexical"]["leaf"]
            primitive = leaf["primitive"]
            label = primitive if isinstance(primitive, str) else next(iter(primitive))
            assert label in {
                "MatrixScalarAccess", "CompositePack", "EnumPack",
                "RecordFieldAccess", "SequenceLength",
            }, (site, label)
            kinds[label] += 1
        else:
            assert kind in {"Structural", "Scalar", "Initialize", "Latch"}
            kinds[kind] += 1
        nxt = next_sites(site)
        if not nxt:
            assert term(site)["Scalar"] in ("Reject", "IntegrityFailure")
            rejected += 1
        pending.extend(nxt)
    assert visited and len(visited) < 1200
    return visited, dict(kinds), rejected

const = {c["value"]: c["constant"]["data"] for c in plan["constants"]}

[(seek, route)] = routes
phase = route["phase"]
lazy = route["scopes"][1]["source"]
words = [route["word"], coverage["sliding_probes"][str(lazy)]["Ok"]["word"]]
primary_inputs, prologue = fields(seek, [0, 1, 2, 4, 6])
lazy_inputs, lazy_entry = fields(lazy, [0, 2, 3, 7, 11, 12])
main = action(prologue, "Scalar")["Primitive"]
assert main["op"] == "U64Lt" and main["operands"] == [route["cursor"], route["limit"]]
primary_entry = true_edge(seek, main["output"])
descriptors = []
for role, scope, entry, inputs, word in zip(
    ["primary", "lazy"], [seek, lazy], [primary_entry, lazy_entry],
    [primary_inputs, lazy_inputs], words, strict=True
):
    exit_site, predecessors = boundary(scope, word)
    region, actions, refusals = pure_region(entry, exit_site)
    assert any(site in region for site in predecessors)
    outside = {(site, nxt) for site in region for nxt in next_sites(site)
               if nxt not in region and nxt != exit_site}
    assert not outside
    assert [plan["values"][i]["definition"]["body"]["Matrix"]["element"] for i in inputs[:2]] == [
        {"UnsignedInteger": "W8"}, {"UnsignedInteger": "W16"},
    ]
    assert all(plan["values"][i]["scalar"]["kind"] == "U64" for i in [*inputs[2:], word])
    descriptors.append(dict(
        role=role, scope=scope, entry=entry, exit=exit_site, input_values=inputs,
        output_value=word, sites=len(region), actions=actions, rejects=refusals,
        input_types=[plan["values"][i] for i in inputs], output_type=plan["values"][word],
    ))
output.write_text(json.dumps(descriptors, indent=2) + "\n")
for row in descriptors:
    print(row["role"], row["entry"], row["exit"], row["sites"], row["actions"])
