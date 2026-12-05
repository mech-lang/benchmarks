"""Verify the archived refusal and, when built, the independent witness package."""
from hashlib import sha256
import json
from pathlib import Path
import sys

evidence = Path(__file__).resolve().parent
checks = evidence / "checks"
phrase = "checked countdown composition admits only one outermost Tail"
disposition = json.loads((evidence / "checkpoint.json").read_text())
assert disposition["status"] == "blocked_checked_admission"
assert disposition["performance"] == {"fixtures": None, "silesia": None}
for name, digest in disposition["files_sha256"].items():
    assert sha256((evidence / name).read_bytes()).hexdigest() == digest, name
for name in ("encoder", "minimized"):
    log = checks / f"{name}.log"
    if log.is_file():
        assert int((checks / f"{name}.exit").read_text()) != 0
        assert phrase in log.read_text(), name
    else:
        assert phrase in (evidence / "release-admission.log").read_text()

if disposition.get("qualification") == "completed_architecture_checkpoint":
    candidate = json.loads((evidence / "diagnostic-candidate/candidate-receipts.json").read_text())
    assert all(p["historical_match"] for p in candidate["diagnostics"]["frozen"]["products"].values())
    source = candidate["diagnostics"]["source"]["products"]
    assert source["metadata.json"]["historical_match"] and source["program.o"]["historical_match"]
    numeric = (checks / "encoder-default-limits.log").read_text()
    assert "required: 8223, limit: 4096" in numeric
    assert disposition["retained_versions_passed"] == list(range(1, 8))
    for version in range(1, 7):
        assert (checks / f"retained-relink/v{version}.exit").read_text().strip() == "0"
    v7 = (checks / "retained-v7-direct.log").read_text()
    assert "source runtime_sha256=" in v7 and "bytecode runtime_sha256=" in v7
    for name in ("direct-admission", "direct-countdown-refusal", "direct-checked-entry", "direct-public-invocation"):
        assert (checks / f"{name}.exit").read_text().strip() == "0"
    assert (checks / "witness-abi-negative.exit").read_text().strip() == "0"
    print("Normal CLI diagnostics, retained compatibility, and negative ABI binding verified")

if len(sys.argv) > 1:
    package = Path(sys.argv[1])
    manifest = json.loads((package / "manifest.json").read_text())
    assert manifest["schema"] == "mech.compact-library-package.v1"
    assert manifest["module"]["transport_version"] == 2
    assert manifest["runtime"]["inline_owner_records"] == 12
    assert manifest["runtime"]["allocator"]["version"] == "2.1.7"
    assert manifest["compiler_sha256"] == disposition["tested_cli_sha256"]
    assert manifest["module"]["sha256"] == (checks / "archived-module-sha256.log").read_text().split()[0]
    assert manifest["files_sha256"]["lib/libmechdeflate.a"] == disposition["witness_archive_sha256"]
    for name, digest in manifest["files_sha256"].items():
        assert sha256((package / name).read_bytes()).hexdigest() == digest, name
    assert (checks / "c-run.exit").read_text().strip() == "0"
    assert "same-context recovery passed" in (checks / "c-run.log").read_text()
    print("Independent witness package bytes, input identities, and C consumer passed")
print("Refusal, archived hashes and absent performance counts verified")
