"""Recheck chronological predecessor insertion, disjoint tally writes and all search returns."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    return {
        "packets": sorted(int(i) for i, p in actions["match_packets"].items() if "Ok" in p),
        "phases": sorted(int(i) for i, p in actions["match_phases"].items() if "Ok" in p),
        "blocks": sorted(int(i) for i, p in actions["medium_blocks"].items() if "Ok" in p),
        "tiles": {i: v["width"] for i, v in actions["tiles"].items() if int(i) in (518, 627)},
        "slot": any("TokenSlot" in (row["bound"] or {}) for row in actions["current_rows"].values()),
        "indexes": {k: [i["maximum"], i["last_slot"], len(i["inserts"])]
                    for k, i in actions["predecessors"].items()},
        "chains": {k: [len(i["walks"]), len(i["writes"])]
                   for k, i in actions["linked_searches"].items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "future-head": ("next[c] = bt-narrow16(bits/wrapping-add(position, 3u64))",
                        "next[c] = bt-narrow16(bits/wrapping-add(position, 4u64))"),
        "crossed-slot": ("next[bits/wrapping-add(base, 1u64)] = prior-b",
                         "next[bits/wrapping-add(base, 1u64)] = prior-d"),
        "overlap": ("length <= 65538u64 && level6-medium-tail-tallies(input)",
                    "length <= 65539u64 && level6-medium-tail-tallies(input)"),
        "wrong-link": ("history[bits/wrapping-add(1u64, bits/and(ordinal, 65535u64))]",
                       "history[bits/wrapping-add(2u64, bits/and(ordinal, 65535u64))]"),
        "overwritten": ("slot := bits/wrapping-add(65537u64, bits/and(symbol, 511u64))",
                        "slot := bits/wrapping-add(65536u64, bits/and(symbol, 511u64))"),
        "short-probe": ("length := (exact? | true => interim | false => extend-length",
                        "length := (exact? | true => available | false => extend-length"),
        "wrong-distance": ("offset := (improved? | true => bits/wrapping-sub(position, prior) | false => distance)",
                           "offset := (improved? | true => bits/wrapping-sub(prior, position) | false => distance)"),
        "stale-word": ("history, byte-readable(input, position)), input, after, end, probe)",
                       "history, byte-readable(input, position)), input, after, end, word)"),
        "zero-progress": ("stop := bits/wrapping-add(picked.position, length)",
                          "stop := bits/wrapping-add(picked.position, 0u64)"),
        "no-recalc": ("recalc := adaptive && position >= recalc-at",
                      "recalc := adaptive && position > recalc-at"),
        "past-slot": ("written[bits/wrapping-add(used, 1u64)] = packed",
                      "written[bits/wrapping-add(used, 2u64)] = packed"),
        "stale-count": ("total := bits/wrapping-add(counts, bits/wrapping-add(length, 4294967295u64))",
                        "total := bits/wrapping-add(counts, bits/wrapping-add(length, 4294967296u64))"),
        "short-sample": ("known := (count < 512u64?", "known := (count < 255u64?"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert original["tiles"] == {"518": 256, "627": 256}
    assert not results["short-sample"]["tiles"]
    assert original["packets"] == [527, 536] and original["phases"] == [526]
    assert original["blocks"] == [517] and original["slot"]
    for name, result in results.items():
        if name not in ("original", "short-sample"):
            assert not result["blocks"] and not result["slot"]
    for case in ("short-probe", "wrong-distance"):
        assert not results[case]["packets"]
    assert not results["zero-progress"]["phases"]
    assert original["indexes"] == {"514": [65538, 65536, 6]}
    assert original["chains"] == {"528": [2, 7], "537": [2, 7]}
    for case in ("future-head", "crossed-slot", "overlap"):
        assert not results[case]["indexes"] and not results[case]["chains"]
    for case in ("wrong-link", "overwritten"):
        assert results[case]["indexes"] == original["indexes"]
        assert not results[case]["chains"]


if __name__ == "__main__":
    main()
