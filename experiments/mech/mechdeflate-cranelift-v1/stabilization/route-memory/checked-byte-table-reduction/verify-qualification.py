"""Offline verification of the fixed M1 byte-table reduction receipt."""
import argparse
import hashlib
import json
from pathlib import Path
import re

MARKER = "[Checked admission inventory] "
SEALED_V8_SHA256 = "543a6829ee4f7cfb1109fc94fac40858812cef75d9a9b96516556d6434e815f7"
BEFORE_SHA256 = "033ace82e1a513948982c62a62c299a9c7e8d407e94cd90209da6cf6edf6d05e"
COUNTS = {
    "checked-nested-byte-table": 6,
    "normal-countdown": 5,
    "normal-checked-entry": 22,
    "normal-invocation": 23,
    "snapshot": 1,
}


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_inventory(checks, name):
    text = (checks / f"{name}.stderr").read_text()
    lines = [line[len(MARKER):] for line in text.splitlines() if line.startswith(MARKER)]
    require(len(lines) == 1, f"{name}: expected exactly one admission inventory")
    return json.loads(lines[0])["nested_byte_tables"], text


def digest_map(path):
    def named_entries(pairs):
        entries = dict(pairs)
        require(len(entries) == len(pairs), f"{path.name}: duplicate digest entry")
        return entries
    return json.loads(path.read_text(), object_pairs_hook=named_entries)


def verify_v8(root):
    reference = root / "sealed-v8-object-files.json"
    require(digest(reference) == SEALED_V8_SHA256, "sealed v8 reference digest does not match 9ca2056f")
    sealed = digest_map(reference)
    current = digest_map(root / "v8-object-files.json")
    names = {
        f"{program}/{form}/{filename}"
        for program in ("pinned", "generality")
        for form in ("source", "bytecode")
        for filename in ("program.mbc", "program.o", "report.json")
    }
    require(sealed.keys() == current.keys() == names, "expected all and only the twelve named v8 objects")
    wrong = sorted(name for name in names if current[name] != sealed[name])
    require(not wrong, f"v8 digest differs from sealed 9ca2056f: {', '.join(wrong)}")


def certified(regions, iteration, label):
    matches = [r for r in regions if r["iteration"] == iteration]
    require(len(matches) == 1, f"{label}: expected exactly one region")
    region = matches[0]
    require(region["status"] == "certified" and region["consumed"] is True, f"{label}: proof was not consumed")
    return region


def verify(root):
    checks = root / "checks"
    pins = json.loads((root / "pins.json").read_text())
    verify_v8(root)
    for name in (*COUNTS, "release-build", "compiler-sha", "release-inputs"):
        require(int((checks / f"{name}.exit").read_text()) == 0, f"{name}: command failed")
    for name, count in COUNTS.items():
        suffix = "stdout" if name == "snapshot" else "log"
        log = (checks / f"{name}.{suffix}").read_text()
        summary = re.findall(r"test result: ok\. (\d+) passed; 0 failed; 0 ignored", log)
        require(summary == [str(count)], f"{name}: expected {count} passing tests, got {summary}")
    inputs = {
        path: value
        for line in (checks / "release-inputs.stdout").read_text().splitlines()
        for value, path in (line.split(None, 1),)
    }
    require(inputs == pins["release_inputs_sha256"], "release inputs differ from pins")
    require(digest(checks / "encoder-before.stderr") == BEFORE_SHA256,
            "before: expected the original frozen refusal log")
    before, before_log = parse_inventory(checks, "encoder-before")
    before_blocker = before["first_outstanding"]
    require(int((checks / "encoder-before.exit").read_text()) == 1
            and before_blocker["site"] == 413 and before_blocker["backedge"] == [414, 413]
            and before_blocker["reason"] in before_log, "before: expected refusal at 414 → 413")

    after, after_log = parse_inventory(checks, "encoder-after")
    sampler = certified(after["regions"], 12, "sampler")
    proof = sampler["proof"]
    require((proof["header"], proof["backedge"], proof["write"]) == (362, [363, 362], 393),
            "after: sampler site identity differs")
    require((proof["cap"], proof["work"]["active_writes"], proof["work"]["terminal_writes"],
             proof["work"]["maximum_write_backing_allocations"], proof["work"]["total_visits"])
            == (4096, 4096, 0, 4096, 4097), "after: sampler work budget differs")
    require(proof["work"]["parent_activations"] is None and proof["work"]["selected_machine_work"] is None,
            "after: local sampler claimed whole-entry or selected-code work")
    require(proof["downstream"]["consuming_read_sites"] == [435],
            "after: sampler consuming-read list must be exactly [435]")
    reduction = certified(after["reductions"], 13, "reduction")
    proof = reduction["proof"]
    require((proof["header"], proof["backedge"], proof["read"]) == (413, [414, 413], 435),
            "after: reduction site identity differs")
    require((proof["cursor_seed"], proof["accumulator_seed"], proof["exclusive_end"],
             proof["known_row_length"], proof["sum_upper_bound"]) == (0, 0, 256, 256, 65_280),
            "after: reduction row, seeds, or numeric ceiling differs")
    work = proof["work"]
    require((work["active_visits"], work["maximum_reads"], work["all_active_visits_read"],
             work["increments"], work["terminal_visits"], work["terminal_reads"], work["total_visits"])
            == (256, 256, True, 256, 1, 0, 257), "after: reduction work budget differs")
    require(work["parent_activations"] is None and work["selected_machine_work"] is None,
            "after: local reduction claimed whole-entry or selected-code work")
    require(all(item["site"] != 413 for item in after["uncertified_nested_regions"]),
            "after: certified reduction remains an unproved obligation")

    blocker = after["first_outstanding"]
    require(int((checks / "encoder-after.exit").read_text()) == 1
            and blocker == after["uncertified_nested_regions"][0]
            and (blocker["site"], blocker["backedge"], blocker["source"])
            == (475, [476, 475], {"node": 0, "block": 33, "local": 7})
            and blocker["reason"] in after_log,
            "after: expected the first remaining admission refusal")
    require(after["whole_entry"]["selected_code"] == "not reached"
            and "compact-stage: machine code" not in after_log, "after: selected code ran")
    output = json.loads((checks / "encoder-output-paths.json").read_text())
    require(output["entries"] == [] and (checks / "encoder-after.stdout").stat().st_size == 0,
            "after: expected an empty fresh output directory")

    compiler, tree = (checks / "release-revision.log").read_text().split()
    return {
        "compiler": {"commit": compiler, "tree": tree,
                     "sha256": (checks / "compiler-sha.stdout").read_text().split()[0]},
        "comparison_start": {"compiler": pins["reviewed_compiler"], "benchmarks": pins["reviewed_benchmark"]},
        "test_counts": COUNTS,
        "v8_forms_match_sealed_receipt": True,
        "sampler": sampler,
        "reduction": reduction,
        "before": before_blocker,
        "after": blocker,
        "archive": "not produced",
        "m1_timings": "unmeasured",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    print(json.dumps(verify(args.receipt), indent=2))
