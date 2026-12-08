"""Weight instruction samples by each file's frozen measured runtime."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from runpy import run_path
from subprocess import check_output

stage = Path(__file__).resolve().parent
root = stage.parent
lab = root.parent
qualified = root / "monotone-window-compiler/guarded-patched"
helpers = run_path(str(lab / "quality-round/summarize-instruction-profile.py"))
locator = run_path(str(lab / "quality-round/profile-current-match-loop.py"))["symbol_range"]
faster = root / "reference-four-exact"
method = {}

def read(path):
    return json.loads(path.read_text())


def match_source(site):
    if 25241 <= site <= 25640 or 26796 <= site <= 27195:
        return "Index preparation"
    if 25683 <= site <= 26648 or 27196 <= site <= 28280:
        return "Parsing and match search"
    if 28766 <= site <= 30566 or 31394 <= site <= 32229:
        return "Codebooks and output"
    return "Other or unmapped"


mech = read(stage / "mech-locations.json")
values = Counter()
mech_offsets = {}
for offset, seconds in mech["weighted_pc_seconds"].items():
    location = mech["locations"][offset]
    site = location["site"]
    if site is not None:
        phase = match_source(site)
    else:
        options = {match_source(site) for site in location["block_sites"]}
        phase = options.pop() if len(options) == 1 else "Other or unmapped"
    values[phase] += seconds
    mech_offsets[offset] = phase
for symbol, seconds in mech["function_seconds"].items():
    if m := re.fullmatch(r"_mech_compact_numeric_(\d+)(?:_vector)?", symbol):
        values[match_source(int(m[1]))] += seconds
    elif symbol != "_mech_compact_closed_v2":
        values["Other or unmapped"] += seconds
mech_total = sum(file["baseline_seconds"] for file in mech["samples"].values())
values["Other or unmapped"] += mech_total - sum(values.values())
method["mech"] = {"estimated_seconds": dict(values), "reference_seconds": mech_total, "pc_categories": mech_offsets}

times = read(qualified / "holdout/summary.json")["per_file"]
reference_times = {name: sum(record["libdeflate_median_ms"].values()) / 2000 for name, record in times.items()}
four = [read(faster / "screen" / f"{direction}.json") for direction in ("forward", "reverse")]
four_times = {name: sum(direction[name]["median_ns_per_call"]["candidate"] for direction in four) / 2e9 for name in four[0]}

def c_phase(frames, index_end):
    if any(re.search(r"(?:hc_matchfinder_(?:init|slide_window|skip_bytes)|matchfinder_(?:init|rebase)) ", row)
           for row in frames):
        return "Index preparation"
    for row in frames:
        if m := re.search(r"hc_matchfinder_longest_match .*\(hc_matchfinder\.h:(\d+)\)", row):
            return "Index preparation" if int(m[1]) <= index_end else "Parsing and match search"
    if any(re.search(r"\b(?:deflate_(?:flush_block|write\w*|\w*huffman\w*|precompute_huffman_header)|huffman_\w*) ", row)
           for row in frames):
        return "Codebooks and output"
    if any("deflate_compress_lazy" in row for row in frames):
        return "Parsing and match search"
    return "Other or unmapped"

for role, elapsed, index_end in (("libdeflate", reference_times, 239), ("four-predecessors", four_times, 264)):
    folder = stage / role
    debug = stage / f"{role}-debug/worker"
    assert sha256(helpers["native_text"](debug)).hexdigest() == read(folder / "pins.json")["text_sha256"]
    _, _, image = locator(debug, "deflate_compress_lazy")
    weights = Counter()
    raw = {}
    for path in sorted(folder.glob("*.sample.txt")):
        name = path.name.removesuffix(".sample.txt")
        total, pcs, other = helpers["instruction_counts"](path.read_text(), "worker")
        raw[name] = {"total": total, "offset_counts": dict(pcs), "other_counts": dict(other)}
        for offset, count in pcs.items():
            weights[image + offset] += elapsed[name] * count / total
    addresses = sorted(weights)
    symbol_file = folder / "addresses.txt"
    symbol_file.write_text("".join(f"{address:#x}\n" for address in addresses))
    mapped = check_output(["/usr/bin/atos", "-o", debug, "-arch", "arm64",
                           "-inlineFrames", "-d", "|", "-f", symbol_file], text=True)
    callsites = [group.strip().splitlines() for group in mapped.split("|") if group.strip()]
    assert len(callsites) == len(addresses), (len(callsites), len(addresses))
    values = Counter()
    details = {}
    for address, frames in zip(addresses, callsites):
        phase = c_phase(frames, index_end)
        values[phase] += weights[address]
        details[f"{address:#x}"] = {"frames": frames, "seconds": weights[address], "category": phase}
    reference_seconds = sum(elapsed.values())
    values["Other or unmapped"] += reference_seconds - sum(values.values())
    method[role] = {"estimated_seconds": dict(values), "reference_seconds": reference_seconds,
                    "raw_counts": raw, "locations": details}

actors = ("mech", "libdeflate", "four-predecessors")
profile_inputs = {role: read(stage / role / "pins.json") for role in actors}
assert all(len(record["inputs"]) == 12 for record in profile_inputs.values())
assert all(record["verification"] == profile_inputs["libdeflate"]["inputs"][name]["verification"]
           for pins in profile_inputs.values() for name, record in pins["inputs"].items())
report = {"profiles": profile_inputs, "breakdown": method}
(stage / "breakdown.json").write_text(json.dumps(report, indent=2) + "\n")
for role in actors:
    row = method[role]
    print(role, f"{row['reference_seconds']:.3f} s",
          {phase: f"{seconds:.3f} s ({seconds/row['reference_seconds']:.1%})"
           for phase, seconds in row["estimated_seconds"].items()})
