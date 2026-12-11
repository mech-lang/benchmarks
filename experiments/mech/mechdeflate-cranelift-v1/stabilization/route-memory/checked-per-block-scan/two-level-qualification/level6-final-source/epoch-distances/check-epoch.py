"""Check early epoch distances and indexed token count and block progress."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    scanned = actions["indexed_cursors"].get("637", {}).get("Ok", {})
    return {
        "written": "Ok" in actions["counted_writers"].get("626", {}).get("result", {}),
        "epochs": sorted(map(int, actions["epoch_distances"])),
        "chains": sorted(map(int, scanned.get("chains", {}))),
        "matches": "Ok" in actions["indexed_matches"].get("636", {}),
        "block": "Ok" in actions["indexed_blocks"].get("626", {}),
        "slot": any("TokenSlot" in (row.get("bound") or {}) and int(site) > 66000
                    for site, row in actions["current_rows"].items()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "bad-origin": ("seeded[1u64] = 32768u16", "seeded[1u64] = 1u16"),
        "bad-bias": ("bias := bits/wrapping-sub(65536u64, fence)", "bias := bits/wrapping-sub(65535u64, fence)"),
        "swapped-link": ("written[bits/wrapping-add(base, 1u64)] = bt-narrow16(distance-1)",
                         "written[bits/wrapping-add(base, 1u64)] = bt-narrow16(distance-3)"),
        "wrong-next": ("step := level6-indexed-current(links, prior)", "step := level6-indexed-current(links, distance)"),
        "crossed-result": ("links: links, input: input, length: result, distance: chosen",
                           "links: links, input: input, length: best, distance: chosen"),
        "wrong-rank": ("position: position + length}.\n\n// The search rejects links",
                       "position: position + 1u64}.\n\n// The search rejects links"),
        "next-slot": ("written[next] = token", "written[next + 1u64] = token"),
        "count-carry": ("updated := bits/wrapping-add(counts, 4294967297u64)",
                        "updated := bits/wrapping-add(counts, 4294967298u64)"),
        "late-stop": ("step.counts < 214748364800000u64", "step.counts < 214752659767296u64"),
        "stale-limit": ("level6-indexed-write-coded(header, input, begin, end, tokens, words, used)",
                        "level6-indexed-write-coded(header, input, begin, end, tokens, words, end)"),
        "wide-slot": ("token := bits/or(fields, bits/shift-left-wrap(slot, 57u64))",
                      "token := bits/or(fields, bits/shift-left-wrap(slot, 56u64))"),
        "false-terminal": ("final := ((last && terminate)? | true => 1u64 | false => 0u64)\n  written := level6-indexed-flush-adaptive",
                           "final := ((last && terminate)? | true => 0u64 | false => 1u64)\n  written := level6-indexed-flush-adaptive"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert original["epochs"] == [621] and original["chains"] == [638, 645]
    assert original["matches"] and original["block"] and original["slot"]
    assert original["written"]
    for case in changes:
        assert not results[case]["written"]
        if case not in ("stale-limit", "false-terminal"):
            assert not results[case]["block"] and not results[case]["slot"]
    for case in ("bad-origin", "bad-bias", "swapped-link"):
        assert not results[case]["epochs"]
    assert not results["wrong-next"]["chains"]
    assert not results["crossed-result"]["matches"]


if __name__ == "__main__":
    main()
