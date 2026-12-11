"""Check clipped block progress, first-epoch distances, hybrid writes and public exits."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    def proven(group):
        return sorted(int(key) for key, proof in actions[group].items() if "Ok" in proof)
    block = actions["sliding_blocks"].get("269", {}).get("Ok", {})
    outputs = actions["counted_writers"].get("269", {})
    return {
        "bound": [block.get("minimum_advance"), block.get("maximum_span")],
        "history": proven("sliding_history"),
        "links": proven("sliding_links"),
        "queries": sum(len(p.get("Ok", {}).get("reads", {})) for p in actions["sliding_links"].values()),
        "writers": sorted(int(k) for k,v in outputs.get("writers", {}).items() if "Ok" in v),
        "joined": "Ok" in outputs.get("result", {}),
        "published": "Ok" in (actions.get("independent_publication") or {}),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "stalled-probe": ("probe := bt-minimum(bits/wrapping-add(position, 1u64), bt-saturating-sub(last, 1u64))",
                          "probe := bt-minimum(bits/wrapping-add(position, 0u64), bt-saturating-sub(last, 1u64))"),
        "wrong-cap": ("remaining := (step.position < stop) && (sequence/length(step.tokens) < 50000u64)",
                      "remaining := (step.position < stop) && (sequence/length(step.tokens) < 50001u64)"),
        "stale-reset": ("sequence/clear(block.tokens), fixed, block.position",
                        "sequence/clear(tokens), fixed, block.position"),
        "wrong-end": ("written.bitcount, block.heads, block.links, block.through, sequence/clear(block.tokens), fixed, block.position",
                      "written.bitcount, block.heads, block.links, block.through, sequence/clear(block.tokens), fixed, begin"),
        "bad-seed": ("first := (seed? | true => 32768u16 | false => 0u16)",
                     "first := (seed? | true => 32767u16 | false => 0u16)"),
        "wrong-ordinal": ("ordinal := bits/wrapping-add(32768u64, bits/and(position, 32767u64))",
                          "ordinal := bits/wrapping-add(32769u64, bits/and(position, 32767u64))"),
        "wrong-gap": ("distances[level6-window-slot4(position)] = bt-narrow16(bits/wrapping-sub(ordinal, previous4))",
                      "distances[level6-window-slot4(position)] = bt-narrow16(bits/wrapping-sub(ordinal, previous3))"),
        "ring-collision": ("level6-window-slot4(position<u64>) => (out<u64>) :=\n  out := bits/wrapping-add(1u64, bits/and(position, 65535u64))",
                           "level6-window-slot4(position<u64>) => (out<u64>) :=\n  out := bits/wrapping-add(1u64, bits/and(position, 32767u64))"),
        "stale-links": ("written.bitcount, block.heads, block.links, block.through, sequence/clear(block.tokens)",
                        "written.bitcount, block.heads, link-row, block.through, sequence/clear(block.tokens)"),
        "wrong-predecessor": ("next := bits/wrapping-add(distance, level6-window-current(links, prior))",
                              "next := bits/wrapping-add(distance, level6-window-current(links, position))"),
        "wrong-tag": (":Choose(distance, attempts, prior, next, ending)\n  :Choose",
                      ":Choose(distance, attempts, next, prior, ending)\n  :Choose"),
        "stale-flag": ("level6-flush-adaptive(bytes, bitbuf, bitcount, input, begin, block.position, block.tokens, block.frequencies, fixed, final)",
                       "level6-flush-adaptive(bytes, bitbuf, bitcount, input, begin, block.position, block.tokens, block.frequencies, fixed, 0u64)"),
        "stale-prefix": ("middle := block-store-at(first.bytes, first.bitbuf, first.bitcount, input, begin, end, 0u64)",
                         "middle := block-store-at(first.bytes, first.bitbuf, 0u64, input, begin, end, 0u64)"),
        "stale-suffix": ("level6-flush-adaptive(middle.bytes, middle.bitbuf, middle.bitcount, input, end, length",
                         "level6-flush-adaptive(first.bytes, middle.bitbuf, middle.bitcount, input, end, length"),
        "stale-return": ("| false => first)\n  out := ((stream.bitcount > 0u64)? | true => sequence/append(stream.bytes, huff-byte(stream.bitbuf)) | false => stream.bytes)",
                         "| false => first)\n  out := ((stream.bitcount > 0u64)? | true => sequence/append(stream.bytes, huff-byte(stream.bitbuf)) | false => first.bytes)"),
        "bypass": ("| false => level6-indexed-compress(input, output)))).",
                   "| false => sequence/append(output, 0u8))))."),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert original["bound"] == [5000, 305623] and original["history"] == [269]
    assert original["links"] == [282, 288, 297, 304, 313] and original["queries"] == 40
    assert original["writers"] == [355, 357] and original["joined"]
    for case in ("wrong-cap", "stalled-probe", "stale-reset", "wrong-end"):
        assert results[case]["bound"] == [None, None], case
    for case in ("bad-seed", "wrong-ordinal", "wrong-gap", "ring-collision", "stale-links"):
        assert not results[case]["history"], case
    for case in ("wrong-predecessor", "wrong-tag"):
        assert not results[case]["links"], case
    assert original["published"]
    for case in ("stale-flag", "stale-prefix", "stale-suffix", "stale-return"):
        assert not results[case]["joined"], case
    for case in ("stale-flag", "stale-prefix", "stale-suffix", "stale-return", "bypass"):
        assert not results[case]["published"], case


if __name__ == "__main__":
    main()
