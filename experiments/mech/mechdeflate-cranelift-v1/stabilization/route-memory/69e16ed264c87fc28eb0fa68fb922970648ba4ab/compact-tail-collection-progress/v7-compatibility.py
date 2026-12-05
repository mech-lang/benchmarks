"""Compare the six existing checked artifact formats and both call schedules."""
import hashlib
import json
import sys
from pathlib import Path

original, candidate, record = map(Path, sys.argv[1:4])
mode = sys.argv[4]
receipt = json.loads((original / "receipts.json").read_text())["artifacts_sha256"]
historical = {}
compared = {}
schedule_name = "origins-and-roles.rs"
for ver, expected_count, expected_objects in [
    (1, 34, 16), (2, 14, 6), (3, 50, 16), (4, 68, 22), (5, 92, 30), (6, 50, 16),
]:
    root = original / "artifacts" / f"candidate-v{ver}"
    files = sorted(p for p in root.rglob("*") if p.is_file())
    assert len(files) == expected_count
    assert sum(p.suffix == ".o" for p in files) == expected_objects
    for path in files:
        data = path.read_bytes()
        rel = str(path.relative_to(original))
        digest = hashlib.sha256(data).hexdigest()
        assert receipt[rel] == digest, rel
        historical[rel] = digest
        if mode != "compare":
            continue
        new = candidate / path.relative_to(original / "artifacts")
        expected = data
        if ver == 6 and path.name == schedule_name:
            expected = (record / "corrected-parent-v6" / path.parent.name / path.name).read_bytes()
        assert new.read_bytes() == expected, rel
        compared[rel] = hashlib.sha256(expected).hexdigest()
    print(f"v{ver} verified files={len(files)} objects={expected_objects}")
assert len(historical) == 308
if mode == "compare":
    assert len(compared) == 308
    assert sum(historical[path] == sha for path, sha in compared.items()) == 306
    (record / "compatibility.json").write_text(json.dumps({
        "retained_objects": 106,
        "identical_v1_to_v5_files": 258,
        "identical_v6_objects_bytecode_metadata": 48,
        "original_files": historical,
        "reemitted_files": compared,
    }, indent=2, sort_keys=True) + "\n")
