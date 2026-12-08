"""Weight lowered blocks using exact executable PCs and paired file times."""

from bisect import bisect_right
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
from runpy import run_path


def main():
    stage = Path(__file__).resolve().parent
    lab = stage.parent.parent
    start = json.loads((stage / "starting-qualification.json").read_text())
    live = Path(start["worker"])
    captures = stage / "capture"
    samples = stage / "mech"
    profile_pins = json.loads((samples / "pins.json").read_text())

    helpers = run_path(str(lab / "quality-round/summarize-instruction-profile.py"))
    symbol_range = run_path(str(lab / "quality-round/profile-current-match-loop.py"))["symbol_range"]
    code = helpers["native_text"](live)
    digest = sha256(code).hexdigest()
    assert digest == profile_pins["text_sha256"]
    assert helpers["native_text"](captures / "worker") == code
    assert helpers["native_text"](samples / "worker") == code
    name = "mech_compact_closed_v2"
    first, last, base = symbol_range(live, name)
    assert (first, last, base) == symbol_range(captures / "worker", name)
    vcode = (captures / "mapping/native-vcode.asm").read_text()
    expected, footer = vcode.split(";; REGALLOC_INPUT_BEGIN\n", 1)[1].split(";; REGALLOC_INPUT_END\n", 1)
    rows = [(int(i), int(offset)) for i, offset in
            re.findall(r"^;; REGALLOC_BLOCK (\d+) offset=(\d+) ir=", footer, re.M)]
    assert [i for i, _ in rows] == list(range(len(rows)))
    by_offset = {}
    for index, offset in rows:
        if offset < last - first:
            by_offset.setdefault(offset, []).append(index)
    offsets = sorted(by_offset)
    sites = {offset: (next_site - offset) // 4 for offset, next_site in
             zip(offsets, offsets[1:] + [last - first], strict=True)}
    records = json.loads((Path(start["silesia_run"]) / "summary.json").read_text())["per_file"]
    time_mass = Counter()
    visit_mass = Counter()
    attributed = {}
    for case, record in records.items():
        profile = (samples / f"{case}.sample.txt").read_text()
        total, leaves, _ = helpers["instruction_counts"](profile, "worker")
        seconds = sum(record["candidate_median_ms"].values()) / 2000
        attributed[case] = {"total_samples": total, "root_samples": 0, "mapped_samples": 0}
        for offset, hits in leaves.items():
            pc = base + offset - first
            if not 0 <= pc < last - first:
                continue
            attributed[case]["root_samples"] += hits
            i = bisect_right(offsets, pc) - 1
            if i < 0:
                continue
            at = offsets[i]
            width = sites[at]
            if width <= 0:
                continue
            attributed[case]["mapped_samples"] += hits
            mass = seconds * hits / total
            for block in by_offset[at]:
                time_mass[block] += mass
                visit_mass[block] += mass / width

    output = {"attribution": attributed, "native_text_sha256": digest,
              "vcode_sha256": sha256(expected.encode()).hexdigest(), "blocks": len(rows),
              "profiles": {}}
    for label, weights in (("sample-time", time_mass), ("sample-visits", visit_mass)):
        assert max(weights.values()) > 0 and len(weights) > 100
        scale = 65520 / max(weights.values())
        values = [16 + round(weights[i] * scale) for i in range(len(rows))]
        path = stage / f"{label}.json"
        path.write_text(json.dumps({"expected_vcode": expected, "block_frequencies": values}) + "\n")
        output["profiles"][label] = {
            "sha256": sha256(path.read_bytes()).hexdigest(),
            "nonzero_sample_blocks": len(weights),
            "highest_weight_blocks": weights.most_common(8),
        }
    (stage / "weights-summary.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output, indent=2), flush=True)


if __name__ == "__main__":
    main()
