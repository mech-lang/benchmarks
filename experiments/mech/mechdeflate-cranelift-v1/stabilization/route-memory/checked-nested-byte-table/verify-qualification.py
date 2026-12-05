"""Verify the stored compiler gates and plan identities for this fixed input."""
import json
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parent
checks = root / "checks"
pins = json.loads((root / "pins.json").read_text())
statuses = {
    name: int((checks / f"{name}.exit").read_text())
    for name in ("release-build", "compiler-sha", "release-inputs", "encoder", "snapshot",
                 "checked-nested-byte-table", "normal-countdown", "normal-checked-entry",
                 "normal-invocation", "unsafe-boundaries")
}
assert statuses["encoder"] == 1
assert all(status == 0 for name, status in statuses.items() if name != "encoder")
actual = {
    path: digest
    for line in (checks / "release-inputs.stdout").read_text().splitlines()
    for digest, path in (line.split(None, 1),)
}
assert actual == pins["release_inputs_sha256"]
expected_counts = {
    "checked-nested-byte-table": 3, "normal-countdown": 5, "normal-checked-entry": 22,
    "normal-invocation": 23, "snapshot": 1,
}
for name, count in expected_counts.items():
    source = checks / (f"{name}.stdout" if name == "snapshot" else f"{name}.log")
    summary = re.findall(r"test result: ok\. (\d+) passed; 0 failed; 0 ignored", source.read_text())
    assert summary == [str(count)], (name, summary)

text = (checks / "encoder.stderr").read_text()
marker = "[Checked admission inventory] "
inventory = json.loads(next(line[len(marker):] for line in text.splitlines() if line.startswith(marker)))
assert "compact-stage: machine code" not in text
tables = inventory["nested_byte_tables"]
region, = [r for r in tables["regions"] if r["iteration"] == 12]
assert region["status"] == "certified" and region["consumed"], region
proof = region["proof"]
assert (proof["header"], proof["backedge"], proof["exit"]) == (362, [363,362], 410)
assert (proof["seed"], proof["cursor_lane"], proof["cap"], proof["cap_lane"]) == (0,4,4096,3)
assert (proof["offset_add"], proof["write"], proof["increment"]) == (378,393,403)
assert (proof["selector_upper_bound"], proof["work"]["total_visits"], proof["work"]["active_writes"]) == (256,4097,4096)
assert proof["work"]["selected_machine_work"] is None and proof["work"]["parent_activations"] is None
assert proof["initializer"]["header"] == 343
assert (proof["initializer"]["visits"], proof["initializer"]["yields"]) == (257,256)
assert proof["downstream"]["first_use"] == 411 and 13 in proof["downstream"]["tail_consumers"]
assert proof["downstream"]["consuming_read_sites"]
assert tables["whole_entry"]["selected_code"] == "not reached"
blocker = tables["first_outstanding"]
assert blocker["site"] == 413 and blocker["backedge"] == [414,413]
assert blocker["reason"] in text
assert (checks / "encoder.stdout").stat().st_size == 0
if sys.argv[1:]:
    encoder_output = Path(sys.argv[1])
    assert not encoder_output.exists()

pinned = json.loads((root / "v8-object-files.json").read_text())
assert len(pinned) == 12
for case in ("pinned", "generality"):
    for filename in ("program.mbc", "program.o", "report.json"):
        assert pinned[f"{case}/source/{filename}"] == pinned[f"{case}/bytecode/{filename}"]

compiler, tree = (checks / "release-revision.log").read_text().split()
receipt = {
    "compiler": {"commit": compiler, "tree": tree, "comparison_start": pins["compiler_start"],
                 "sha256": (checks / "compiler-sha.stdout").read_text().split()[0]},
    "test_counts": expected_counts,
    "v8_forms_match_sealed_receipt": True,
    "v1_v7_retained_receipt": pins["benchmark_start"],
    "sampler": region,
    "encoder": {"status": "refused", "phase": "checked source admission", "exit": 1,
                "selected_code_reached": False, "first_outstanding": blocker},
    "m1_timings": {"status": "unmeasured", "fixture_wins": None, "silesia_wins": None},
}
print(json.dumps(receipt, indent=2))
