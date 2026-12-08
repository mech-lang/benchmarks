"""Resolve raw instruction samples to the frozen Mech layout."""

from bisect import bisect_right
from collections import Counter
import gzip
import json
from pathlib import Path
import re
from runpy import run_path
from subprocess import check_output

stage = Path(__file__).resolve().parent
root = stage.parent
lab = root.parent
qualified = root / "monotone-window-compiler/guarded-patched"
binary = qualified / "worker"
helpers = run_path(str(lab / "quality-round/summarize-instruction-profile.py"))
locator = run_path(str(lab / "quality-round/profile-current-match-loop.py"))["symbol_range"]
start, end, image = locator(binary, "mech_compact_closed_v2")
with gzip.open(root / "entry-byte-views/profile-mapped/mapping/source-cfg.json.gz", "rt") as handle:
    plan = json.load(handle)
mapping = root / "passive-source-locations/mapping"
locations = json.loads((mapping / "machine-source-ranges.json").read_text())
starts = [item["start"] for item in locations]
assembly = check_output(["otool", "-tvV", binary], text=True)
instructions = {int(address, 16): operation for address, operation
                in re.findall(r"^([0-9a-f]+)\t(.+)$", assembly, re.M)}
symbols = [(int(line.split()[0], 16), line.split()[-1])
           for line in check_output(["nm", "-nm", binary], text=True).splitlines()
           if "(__TEXT,__text)" in line]
symbols.sort()
symbol_addresses = [address for address, _ in symbols]

# A reload can lack a source location. The exact lowering's block map
# provides a second locator for instructions with a surviving IR block.
with gzip.open(root / "suffix-register-weights/mapping/native-vcode.asm.gz", "rt") as handle:
    vcode = handle.read()
block_offsets = {}
for offset, ir in re.findall(r"^;; REGALLOC_BLOCK \d+ offset=(\d+) ir=Some\(block(\d+)\)", vcode, re.M):
    block_offsets.setdefault(int(offset), []).append(int(ir))
block_pcs = sorted(block_offsets)
clif = (mapping / "after-cleanup.clif").read_text()
blocks = re.split(r"^ +block(\d+)(?:\(.*\))?(?: cold)?:\n", clif, flags=re.M)
block_sites = {int(number): sorted(set(int(site, 16) for site in re.findall(r"^@([a-f0-9]+)", body, re.M)))
               for number, body in zip(blocks[1::2], blocks[2::2])}

weighted = Counter()
function_share = Counter()
resolved = {}
rows = json.loads((qualified / "holdout/summary.json").read_text())["per_file"]
samples = {}
for path in sorted((stage / "mech").glob("*.sample.txt")):
    name = path.name.removesuffix(".sample.txt")
    count, leaves, elsewhere = helpers["instruction_counts"](path.read_text(), "worker")
    seconds = sum(rows[name]["candidate_median_ms"].values()) / 2000
    samples[name] = dict(total=count, unexplained=elsewhere, offsets=dict(leaves), baseline_seconds=seconds)
    for offset, hits in leaves.items():
        address = offset + image
        attribute = hits / count * seconds
        symbol_index = bisect_right(symbol_addresses, address) - 1
        symbol = symbols[symbol_index][1] if symbol_index >= 0 else "before named text"
        function_share[symbol] += attribute
        if not start <= address < end:
            continue
        pc = address - start
        weighted[pc] += attribute
        if pc in resolved:
            continue
        index = bisect_right(starts, pc) - 1
        selected = locations[index] if index >= 0 and pc < locations[index]["end"] else None
        native_block = bisect_right(block_pcs, pc) - 1
        ir = block_offsets[block_pcs[native_block]] if native_block >= 0 else []
        sites = sorted({site for block in ir for site in block_sites.get(block, [])})
        resolved[pc] = {
            "instruction": instructions.get(address),
            "site": selected["site"] if selected and selected["site"] < len(plan["sites"]) else None,
            "block_sites": sites,
            "ir_blocks": ir,
        }

span_seconds = Counter()
for offset, seconds in weighted.items():
    span_seconds[offset // 1024 * 1024] += seconds
for offset, seconds in span_seconds.most_common(25):
    hottest = sorted(((pc, value) for pc, value in weighted.items() if offset <= pc < offset + 1024),
                     key=lambda item: -item[1])[:3]
    print(f"{offset}: {seconds:.5f} s", [(pc, resolved[pc]["site"] or resolved[pc]["block_sites"],
                                             resolved[pc]["instruction"]) for pc, _ in hottest])
print("functions", function_share.most_common(12))
result = {"samples": samples, "weighted_pc_seconds": weighted, "locations": resolved, "function_seconds": function_share}
(stage / "mech-locations.json").write_text(json.dumps(result, indent=2) + "\n")
