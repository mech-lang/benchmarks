"""Record the normal CLI's diagnostics, refusal, and per-file identities."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import sys

dist = Path(sys.argv[1])
checks = Path(sys.argv[2])
historical = json.loads((dist / "historical/encoder-manifest.json").read_text())
expected = {row["path"]: row["sha256"] for row in historical["files"]}
products = ("program.mecb", "metadata.json", "program.o")
refusals = {}
for name in ("encoder", "minimized"):
    assert int((checks / f"{name}.exit").read_text()) != 0
    log = (checks / f"{name}.log").read_text()
    refusal = "checked countdown composition admits only one outermost Tail"
    assert refusal in log
    prefix = "[Checked admission inventory] "
    inventory = next(json.loads(line[len(prefix):]) for line in log.splitlines() if line.startswith(prefix))
    counts = Counter(row["kind"] for row in inventory["loops"])
    (checks / f"{name}-inventory.json").write_text(json.dumps(inventory, indent=2, sort_keys=True) + "\n")
    refusals[name] = {
        "reason": refusal,
        "reachable_blocks": inventory["reachable_blocks"],
        "total_blocks": inventory["total_blocks"],
        "loop_kinds": counts,
        "published": False,
    }
    assert not (dist / ("mechdeflate" if name == "encoder" else name)).exists()
diagnostics = {}
for role, directory in [("source", "encoder-reference"), ("frozen", "encoder-frozen")]:
    package = dist / directory
    manifest = json.loads((package / "manifest.json").read_text())
    profiles = sorted(row["compiler_sha256"] for row in manifest["profiles"] if row["status"] == "selected")
    assert len(profiles) == 5
    for row in manifest["files"]:
        assert sha256((package / row["path"]).read_bytes()).hexdigest() == row["sha256"]
    diagnostics[role] = {
        "compiler": manifest["producer"],
        "target": manifest["target_triple"],
        "input": manifest["input"],
        "profiles": profiles,
        "products": {p["path"]: {"sha256": p["sha256"], "historical_match": p["sha256"] == expected[p["path"]]}
                     for p in manifest["files"] if p["path"] in products},
    }
print(json.dumps({"diagnostics":diagnostics, "refusals":refusals}, indent=2, sort_keys=True))
