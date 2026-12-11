"""Check grouped history walks and dense Huffman symbol gathers."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    tables = actions["alphabets"]
    return {
        "indexes": sorted(int(index) for index in actions["forward_indexes"]),
        "accesses": sorted(int(site) for site, proof in actions["current_rows"].items()
                           if "ForwardIndex" in (proof.get("bound") or {})),
        "gathers": sorted(int(scope) for scope in tables["gathers"]),
        "packed": sorted(record["write"] for record in tables["gathers"].values()),
        "uncovered_writes": [item["site"] for item in actions["uncovered"]
                             if item["operation"] == "MatrixIndexedReplace"
                             and item["scope"] in (448, 466, 490, 553, 571, 595)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "inclusive-lookahead": ("out := (after < stop?", "out := (after <= stop?"),
        "misaligned-fence": ("bits/and(position, 18446744073709518848u64), 32768u64)",
                             "bits/and(position, 18446744073709518848u64), 32767u64)"),
        "link-overshoot": ("written[bits/wrapping-add(base, 3u64)] = bt-narrow16(distance-3)",
                           "written[bits/wrapping-add(base, 5u64)] = bt-narrow16(distance-3)"),
        "uncleared-lane": ("remaining := bits/and(group, bits/not(bits/shift-left-wrap(65535u64, shift)))",
                           "remaining := bits/and(group, bits/not(bits/shift-left-wrap(255u64, shift)))"),
        "overlapping-ordinal": ("bits/or(bits/wrapping-add(sym, lane), bits/shift-left-wrap(count, 10u64))",
                                "bits/or(bits/wrapping-add(sym, lane), bits/shift-left-wrap(count, 7u64))"),
        "short-count": ("level6-short-pack-live(remaining, sym, next, used + 1u64)",
                        "level6-short-pack-live(remaining, sym, next, used + 0u64)"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert {514, 515, 622, 623} <= set(original["indexes"])
    assert {514, 515}.isdisjoint(results["inclusive-lookahead"]["indexes"])
    assert {622, 623}.isdisjoint(results["misaligned-fence"]["indexes"])
    assert 65862 in original["accesses"] and 65862 not in results["link-overshoot"]["accesses"]
    assert 65858 in results["link-overshoot"]["accesses"]
    grouped = {447, 465, 552, 570}
    assert grouped | {490, 595} <= set(original["gathers"])
    assert not original["uncovered_writes"]
    for name in ("uncleared-lane", "overlapping-ordinal", "short-count"):
        assert grouped.isdisjoint(results[name]["gathers"])
        assert {490, 595} <= set(results[name]["gathers"])
        assert len(results[name]["uncovered_writes"]) == 4


if __name__ == "__main__":
    main()
