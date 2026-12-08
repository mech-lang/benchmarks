"""Map samples from the current frozen Mech worker to its stack reloads."""

from bisect import bisect_right
from collections import Counter
import json
from pathlib import Path
import re
from runpy import run_path
from subprocess import check_output


stage = Path(__file__).resolve().parent
root = stage.parent
lab = root.parent
current = json.loads((root / "latest-qualified.json").read_text())
worker = Path(current["worker"])
profile = stage / "mech"
timings = json.loads((Path(current["silesia_run"]) / "summary.json").read_text())["per_file"]
reader = run_path(str(lab / "quality-round/summarize-instruction-profile.py"))
find = run_path(str(lab / "quality-round/profile-current-match-loop.py"))["symbol_range"]
start, end, image = find(worker, "mech_compact_closed_v2")
assembly = check_output(["/usr/bin/otool", "-tvV", worker], text=True)
instructions = {int(address, 16): op for address, op in
                re.findall(r"^([0-9a-f]+)\t(.+)$", assembly, re.M)}
ranges = json.loads((stage / "mapping/machine-source-ranges.json").read_text())
starts = [span["start"] for span in ranges]
weights = Counter()
per_input = {}
positions = {}
stack = Counter()
for recording in sorted(profile.glob("*.sample.txt")):
    name = recording.name.removesuffix(".sample.txt")
    total, leaves, other = reader["instruction_counts"](recording.read_text(), "worker")
    elapsed = sum(timings[name]["candidate_median_ms"].values()) / 2000
    per_input[name] = {"samples": total, "estimated_seconds": elapsed,
                       "unmapped": dict(other)}
    for offset, count in leaves.items():
        address = image + offset
        if not start <= address < end:
            continue
        pc = address - start
        weighted_count = elapsed * count / total
        weights[pc] += weighted_count
        if pc not in positions:
            op = instructions.get(address, "")
            i = bisect_right(starts, pc) - 1
            site = ranges[i]["site"] if i >= 0 and pc < ranges[i]["end"] else None
            home = re.search(r"^ldr\tx\d+, \[sp, #(0x[0-9a-f]+|\d+)\]", op)
            positions[pc] = {"instruction": op, "site": site,
                             "stack_offset": int(home[1], 0) if home else None}
        home = positions[pc]["stack_offset"]
        if home is not None:
            stack[home] += weighted_count
stats = {"by_input": per_input, "pc_seconds": dict(weights), "locations": positions,
         "stack_load_seconds": dict(stack)}
(stage / "ranked-stack-reloads.json").write_text(json.dumps(stats, indent=2) + "\n")
print("stack loads by weighted sample", [(hex(slot), round(time, 5)) for slot, time in stack.most_common(10)])
for pc, time in weights.most_common(12):
    print(hex(pc), round(time, 5), positions[pc])
