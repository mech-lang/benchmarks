"""Sample the current qualified worker on the closest short fixture."""

from bisect import bisect_right
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from runpy import run_path
from subprocess import check_output, run


stage = Path(__file__).resolve().parent
root = stage.parent
lab = root.parent
profile = root / "post-retry-profile"
summary = json.loads((stage / "starting-qualification.json").read_text())
assert json.loads((profile / "starting-qualification.json").read_text()) == summary
fixture = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip")
index = fixture / "evidence/route-memory-tools/fixture-preparation/fixtures.json"
case, = (row for row in json.loads(index.read_text()) if row["name"] == "prefix-natural-8192")
evidence = lab.parent / "benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1/fixture-parity/measure.py"
worker = profile / "worker"
qualified = Path(summary["worker"])
streams = run_path(str(evidence))["verify"](case, {"qualified": qualified, "profile": worker,
                                               "libdeflate": lab / "libdeflate"})
assert streams["qualified"] == streams["profile"] == streams["libdeflate"]
pins = json.loads((profile / "build-pins.json").read_text())
assert sha256(worker.read_bytes()).hexdigest() == pins["profile_worker"]
assert sha256(qualified.read_bytes()).hexdigest() == pins["qualified_worker"]
sample = run([worker, case["input"], case["prefix"], str(case["capacity"])],
             input="1\n64000\n0\n", text=True, capture_output=True, check=True)
ready, warm, measured = sample.stdout.splitlines()
assert ready == "READY" and all(int(row.split()[1]) == streams["profile"]["bytes"] for row in (warm, measured))
header, *raw = sample.stderr.splitlines()
slide, count, dropped = map(int, re.fullmatch(r"slide (-?\d+) samples (\d+) dropped (\d+)", header).groups())
assert count == len(raw) and count > 100 and dropped == 0
(stage / "short-sample.pcs").write_text(sample.stderr)

symbols = run_path(str(root / "guarded-history-fill/check-link.py"))["symbols"](worker)
ranked = sorted((address, name) for name, address in symbols.items())
addresses = [address for address, _ in ranked]
assembly = {int(q, 16): line for q, line in re.findall(
    r"^([0-9a-f]+)\t(.+)$", check_output(["/usr/bin/otool", "-tv", worker], text=True), re.M
)}
pcs = Counter(int(pc, 16) - slide for pc in raw)
groups, rows = Counter(), []
for pc, hits in pcs.most_common():
    if pc in assembly:
        base, symbol = ranked[bisect_right(addresses, pc) - 1]
        offset = pc - base
    else:
        symbol, offset = "Outside executable text", None
    groups[symbol] += hits
    rows.append({"samples": hits, "offset": offset, "symbol": symbol, "instruction": assembly.get(pc)})
assert all(not symbol.startswith("_mech_guarded_history_fill_parser") for symbol in groups)
data = {"fixture": case["name"], "samples": count, "pins": pins, "stream": streams["profile"],
        "groups": dict(groups.most_common()), "locations": rows}
(stage / "short-profile.json").write_text(json.dumps(data, indent=2) + "\n")
print(count, groups.most_common(5))
for row in rows[:18]:
    print(row)
