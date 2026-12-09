#!/usr/bin/env python3
"""Mutate temporary reduced scan sources and assert specific local proofs."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import subprocess
import sys

probe, fixture, destination = map(lambda x: Path(x).resolve(), sys.argv[1:])
destination.mkdir()
text = fixture.read_text()
assert sha256(fixture.read_bytes()).hexdigest() == "55f8944a40ed8e8882db638c941f17cf1229920f733348966d9b4e40895ad00c"

def change(section, old, new):
    start = text.index("\n" + section + "(")
    end = text.index("\n\n", start)
    body = text[start:end]
    assert body.count(old) == 1, (section, old)
    return text[:start] + body.replace(old, new) + text[end:]

old_hash = "bits/and(hash3, 65535u64)"
old_slot = "bits/wrapping-add(131072u64, bits/wrapping-mul("
cases = {
    "baseline": text,
    "wider-hash-mask": change("bt-advance", old_hash, "bits/and(hash3, 131071u64)"),
    "missing-hash-mask": change("bt-advance", old_hash, "hash3"),
    "second-word-overshoot": change("bt-advance", "older := tables[bits/wrapping-add(slot3, 2u64)]", "older := tables[bits/wrapping-add(slot3, 3u64)]"),
    "wrapping-slot-add": change("bt-advance", old_slot, "bits/wrapping-add(18446744073709551615u64, bits/wrapping-mul("),
    "shorter-initializer": change("optimal-compress", "initial-nodes(262144u64)", "initial-nodes(262143u64)"),
    "stale-replacement": change("bt-advance", "node4 := mf[", "node4 := tables["),
    "stale-rebase": change("optimal-advance-position", "bt-advance(mf, hash3", "bt-advance(tables, hash3"),
    "wrong-row-length": change("optimal-sample-literal", "literal := byte(input, position)", "literal := ((position < sequence/length(observations))? | true => byte-readable(input, position) | false => 0u64)"),
    "stale-counter-return": change("optimal-merge-observation", "fresh: next-fresh", "fresh: new-observations"),
    "stale-public-output": change("optimal-compress", "| false => stream.bytes).", "| false => bytes)."),
}

def check(name, contents):
    p = destination / (name + ".mec")
    p.write_text(contents)
    completed = subprocess.run([probe, p, "0", "1"], capture_output=True, text=True)
    (destination / (name + ".stderr")).write_text(completed.stderr)
    (destination / (name + ".log")).write_text(completed.stdout)
    assert completed.returncode == 0, (name, completed.stderr[-1200:])
    forms = {}
    typed = {}
    for line in completed.stdout.splitlines():
        if not line.startswith("proof "):
            continue
        _, form, payload = line.split(" ", 2)
        inventories = [scan["inventory"] for scan in json.loads(payload).values() if scan["inventory"]]
        assert len(inventories) == 1, (name, list(json.loads(payload)))
        inventories = inventories[0]
        typed[form] = inventories
        owners = inventories["ownership"]
        transfers = owners["frames"]["transfers"]
        missing = [item for item in transfers if item["unresolved"]]
        materialized_reads = [
            item for item in inventories["effects"]
            if item["effect"]["operation"] == "CollectionElementRead"
        ]
        assert len(materialized_reads) == 1, (name, materialized_reads)
        proof = lambda effect: (effect["proven_extent"] or {}).get("proof")
        reads = [proof(effect) for effect in inventories["effects"]
                 if effect["effect"]["operation"] == "MatrixScalarAccess"
                 and effect["effect"]["rows"][0]["kind"] == "U16Row"]
        assert len(reads) == 9, (name, len(reads))
        publication, = [proof(effect) for effect in inventories["effects"] if effect["effect"]["operation"] == "publication"]
        counter_projections = [proof(effect) for effect in inventories["effects"]
                               if effect["effect"]["operation"] == "RecordFieldAccess"
                               and effect["effect"]["result"]["kind"] == "U32Row"]
        counter_projection_count = sum(row is not None for row in counter_projections)
        unproved_input_reads = [effect["site"] for effect in inventories["effects"]
                                if effect["effect"]["operation"] == "MatrixScalarAccess"
                                and effect["effect"]["rows"][0]["kind"] == "U8"
                                and effect["proven_extent"] is None]
        if name == "baseline":
            assert all(reads) and publication
            assert counter_projection_count >= 40 and not unproved_input_reads
            assert len(inventories["loops"]) == 35 and not inventories["first_unresolved_loop"]
            assert len(inventories["effects"]) == 288
            # The isolated probe has no external fixed-member sampler facts.
            assert [e["site"] for e in inventories["unresolved_effects"]] == [393, 428]
            assert inventories["source_gap"]["site"] == 393
            assert materialized_reads[0]["proven_extent"]["element_bytes"] == 2
            assert len(transfers) == 637 and not missing and not owners["unresolved"]
            assert len(owners["frames"]["retirements"]) == 357
            assert len(owners["buffer_calls"]) == 43 and inventories["owns_backing"]
            assert not inventories["first_unresolved_ownership"]
            assert [read["range"] for read in reads[:2]] == [
                {"minimum": 131073, "maximum": 262143},
                {"minimum": 131074, "maximum": 262144},
            ]
            assert all(read["initialized"]["row"]["extent"]["minimum"] == 262144 for read in reads)
        elif name in ("wider-hash-mask", "missing-hash-mask", "wrapping-slot-add", "stale-rebase"):
            assert reads[0] is None and reads[1] is None, (name, reads[0], reads[1])
        elif name in ("second-word-overshoot", "shorter-initializer"):
            assert reads[0] and not reads[1], (name, reads[0], reads[1])
            if name == "shorter-initializer":
                assert reads[0]["initialized"]["row"]["extent"]["minimum"] == 262143
        elif name == "stale-replacement":
            assert reads[0] and reads[1] and not reads[2], (name, reads[:3])
        elif name == "wrong-row-length":
            assert all(reads) and unproved_input_reads, name
        elif name == "stale-counter-return":
            assert all(reads) and counter_projection_count < 40, (name, counter_projection_count)
            assert missing and inventories["first_unresolved_ownership"], name
        elif name == "stale-public-output":
            assert all(reads) and not publication, (name, reads, publication)
            assert any(row["role"] == "publish" and row["unresolved"] == "current_public_result"
                       for row in missing), name
        forms[form] = {"reads": reads, "publication": publication, "counter_projection_count": counter_projection_count, "unproved_input_reads": unproved_input_reads,
                       "unproved_transports": len(missing)}
    assert set(forms) == {"source", "decoded"} and forms["source"] == forms["decoded"], name
    assert typed["source"] == typed["decoded"], name
    return {"name": name, "timing": False, "source_and_decoded_match": True,
            "input_sha256": sha256(p.read_bytes()).hexdigest(),
            "bounded_table_reads": sum(row is not None for row in forms["source"]["reads"]),
            "counter_projections": forms["source"]["counter_projection_count"],
            "unproved_input_reads": forms["source"]["unproved_input_reads"],
            "unproved_transports": forms["source"]["unproved_transports"],
            "publication_proven": forms["source"]["publication"] is not None}

with ThreadPoolExecutor(max_workers=2) as pool:
    receipts = list(pool.map(lambda p: check(*p), cases.items()))
(destination / "receipts.json").write_text(json.dumps(receipts, indent=2) + "\n")
for receipt in receipts:
    print(receipt["name"], receipt["bounded_table_reads"], receipt["publication_proven"])
