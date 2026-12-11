"""Check token count versus initialized slots, ordered literal gaps and prefix handoff."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    output = actions["counted_writers"].get("517", {})
    indexed = actions["indexed_cursors"].get("637", {}).get("Ok", {})
    return {
        "scopes": [r["source"] for r in indexed.get("scopes", [])],
        "reads": len(indexed.get("reads", {})),
        "endings": sorted(map(int, indexed.get("endings", {}))),
        "used": sum("Indexed" in (v.get("bound") or {}) for v in actions["current_rows"].values()),
        "accepted": "Ok" in output.get("result", {}),
        "writer": "Ok" in output.get("writers", {}).get("616", {}),
        "unproved": [r["site"] for r in actions["uncovered"] if 64600 <= r["site"] <= 65660],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "skip-room": ("span := after <= stop && bits/wrapping-add(after, 4u64)",
                      "span := after <= stop && bits/wrapping-add(after, 2u64)"),
        "skip-width": ("bits/shift-right-wrap(bits/trailing-zeros(live), 4u64)",
                       "bits/shift-right-wrap(bits/trailing-zeros(live), 3u64)"),
        "zero-step": ("level6-indexed-next-live(match.links, bits/wrapping-add(position, 1u64)",
                      "level6-indexed-next-live(match.links, bits/wrapping-add(position, 0u64)"),
        "bad-extent": ("literals := found.position - position\n  counted := optimal-literal-counts",
                       "literals := found.position - begin\n  counted := optimal-literal-counts"),
        "false-hit": ("false => {links: links, input: input, length: 0u64, distance: 0u64})\n  delta",
                      "false => {links: links, input: input, length: 0u64, distance: 1u64})\n  delta"),
        "bad-tail": ("tail := bt-saturating-sub(best, 3u64)\n  found := (tail != 0u64?\n    | true => level6-indexed-ending",
                     "tail := bt-saturating-sub(best, 2u64)\n  found := (tail != 0u64?\n    | true => level6-indexed-ending"),
        "wrong-count": ("input, begin, end, begin, tokens, words, 0u64, used).",
                        "input, begin, end, begin, tokens, words, 0u64, end)."),
        "wrong-position": ("bits/and(bits/shift-right-wrap(token, 24u64), 65535u64)",
                           "bits/and(bits/shift-right-wrap(token, 25u64), 65535u64)"),
        "wrong-gap": ("2u64 => level6-medium-prefix-two(", "3u64 => level6-medium-prefix-two("),
        "extra-literal": ("level6-literal-tail(input, position, 2u64, words)",
                          "level6-literal-tail(input, position, 3u64, words)"),
        "stale-pair": ("level6-accumulate(prefix.bytes, prefix.bitbuf, prefix.bitcount, code, width)",
                       "level6-accumulate(earlier.bytes, prefix.bitbuf, prefix.bitcount, code, width)"),
        "old-header": ("level6-medium-write-tokens(header.bytes, header.bitbuf, header.bitcount, input, begin,",
                       "level6-medium-write-tokens(bytes, header.bitbuf, header.bitcount, input, begin,"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert original["accepted"] and original["writer"] and not original["unproved"]
    for name in ("wrong-count", "wrong-position", "wrong-gap", "extra-literal", "stale-pair", "old-header"):
        assert not results[name]["accepted"] and results[name]["unproved"]

    assert original["scopes"] == [637, 643, 644]
    assert original["endings"] == [638, 645] and original["reads"] == original["used"] == 25
    for name in ("skip-room", "skip-width", "zero-step"):
        assert not results[name]["scopes"]
    assert 643 not in results["bad-extent"]["scopes"]
    assert 644 not in results["false-hit"]["scopes"]
    assert not results["bad-tail"]["endings"]


if __name__ == "__main__":
    main()
