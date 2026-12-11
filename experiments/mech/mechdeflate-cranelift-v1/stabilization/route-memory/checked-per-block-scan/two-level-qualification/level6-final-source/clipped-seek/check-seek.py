"""Check clipping, independent incoming rank advances, and guarded lookahead."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    seeks = actions["clipped_seeks"]
    groups = (277, 279, 294, 296, 310, 312)
    rows = [r for r in actions["uncovered"] if r["scope"] in groups]
    return {
        "absent": [r["scope"] for r in rows if r["operation"] == "Latch"],
        "reads": sum(r["operation"] == "MatrixScalarAccess" for r in rows),
        "seeks": {key: [proof["room"], len(proof["reads"])] for key, proof in seeks.items()},
        "joined": bool(actions["strides"].get("525", {}).get("alternative_update")),
        "linked": sum(access["linked"] is not None for access in seeks.get("527", {}).get("reads", {}).values()),
        "missing_reads": [x["site"] for x in actions["uncovered"]
                          if x["scope"] in (527, 533, 535) and x["operation"] == "MatrixScalarAccess"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "misaligned": ("bits/and(start, 18446744073709535232u64)", "bits/and(start, 18446744073709518848u64)"),
        "past-reserve": ("stop := bt-minimum(fence, bits/wrapping-sub(input-length, 4u64))",
                         "stop := bt-minimum(fence, bits/wrapping-sub(input-length, 3u64))"),
        "short-stride": ("step := (four? | true => 4u64 | false => 1u64)",
                         "step := (four? | true => 4u64 | false => 0u64)"),
        "beyond-request": ("position < last && probe >= indexed-through",
                           "position < last && position >= indexed-through"),
        "stale-start": ("ready.heads, ready.links, ready.through, input, position, input-length)",
                        "ready.heads, ready.links, indexed-through, input, position, input-length)"),
        "stalled-arm": ("level6-medium-count-used(history, cutoff, at + 1u64, used))",
                        "level6-medium-count-used(history, cutoff, at + 0u64, used))"),
        "stalled-seek": ("bits/wrapping-add(position, 1u64), end, limit, last, floor)",
                         "bits/wrapping-add(position, 0u64), end, limit, last, floor)"),
        "short-room": ("available >= 8u64?\n    | true => (floor < nice?",
                       "available >= 7u64?\n    | true => (floor < nice?"),
        "future-link": ("live := node > cutoff && node <= position && best < maximum",
                        "live := node > cutoff && node <= maximum && best < maximum"),
        "wide-tally": ("history, input, position, limit), position: limit, word: 0u64",
                       "history, input, position, limit + 1u64), position: limit, word: 0u64"),
        "long-ending": ("tail := bt-saturating-sub(best, 3u64)\n  offset := bits/wrapping-add(position, tail)",
                        "tail := bt-saturating-sub(best, 2u64)\n  offset := bits/wrapping-add(position, tail)"),
        "empty-defer": ("byte-readable(input, position)), input, after, end, probe)",
                        "byte-readable(input, position)), input, after, end, word)"),
        "late-probe": ("length < available && available >= 6u64\n  after := bits/wrapping-add(position, 1u64)\n  available-next",
                       "length < available && available >= 4u64\n  after := bits/wrapping-add(position, 1u64)\n  available-next"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert not results["original"]["absent"] and not results["original"]["reads"]
    for name in ("misaligned", "past-reserve", "short-stride", "stale-start"):
        assert set(results[name]["absent"]) == {277, 279, 294, 296, 310, 312}
        assert results[name]["reads"] == 36
    assert set(results["beyond-request"]["absent"]) == {277, 279}
    assert results["beyond-request"]["reads"] == 12
    assert original["joined"] and not results["stalled-arm"]["joined"]
    assert original["seeks"]["527"] == [5, 21] and original["linked"] == 4
    assert original["seeks"]["535"] == [1, 1] and not original["missing_reads"]
    assert original["seeks"]["536"] == [5, 21]
    assert all(results["long-ending"]["seeks"][key] == [5, 17] for key in ("527", "536"))
    assert "536" not in results["empty-defer"]["seeks"]
    assert results["late-probe"]["seeks"]["536"][1] < 21
    assert "527" not in results["stalled-seek"]["seeks"]
    assert results["short-room"]["seeks"]["527"] == [5, 20]
    assert results["future-link"]["linked"] == 0
    assert "535" not in results["wide-tally"]["seeks"]


if __name__ == "__main__":
    main()
