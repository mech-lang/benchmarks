"""Check the finite short parser and its carried history and token positions."""
import argparse
from pathlib import Path
import runpy
import subprocess
import sys


def facts(actions):
    rows = actions["uncovered"]
    return {
        "absent_output": [r["operation"] for r in rows if r["scope"] in (511, 512)
                          or (r["scope"] is None and 55095 <= r["site"] < 55935)],
        "absent_tally": any(r["scope"] == 443 and r["operation"] == "MatrixScalarAccess" for r in rows),
        "headers": sorted(map(int, actions["alphabets"]["tables"]["writers"])),
        "scope_gaps": [r["scope"] for r in rows if r["scope"] in (408, 409, 443)
                       and r["operation"] == "Latch"],
        "reads": [sum(r["scope"] == scope and r["operation"] == "MatrixScalarAccess"
                      for r in rows) for scope in (408, 409)],
        "stale": any(r["scope"] == 408 and r["operation"] == "SequenceAppend" for r in rows),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    library = args.checkout.resolve() / "libraries/mechdeflate"
    source = subprocess.check_output([sys.executable, "-B", library / "assemble-level6.py"]).decode()
    name = "block-write-dynamic-header"
    call = name + "(bytes, 0u64, 0u64, 1u64, priced.precode,"
    definition = source[source.index(name + "(bytes<[u8]>"):]
    definition = definition[:definition.index(".\n") + 1]
    # Mutating the common writer also invalidates the earlier phase route.
    # Duplicate it for this call so the targeted proof can be observed.
    first = source.index("level6-short-write-compressed(bytes<[u8]>")
    region = source[first:source.index(call, first) + len(call)]

    def local(before, after):
        assert definition.count(before) == 1 and region.count(call) == 1
        changed = "local-" + definition.replace(before, after)
        return region, changed + "\n\n" + region.replace(call, "local-" + call)

    changes = {
        "old-header": ("level6-write-tokens(header.bytes, header.bitbuf, header.bitcount, input, 0u64, end,",
                       "level6-write-tokens(bytes, header.bitbuf, header.bitcount, input, 0u64, end,"),
        "old-list": ("level6-short-price-flush(bytes, input, length, matched.tokens, matched.heads)",
                       "level6-short-price-flush(bytes, input, length, tokens, matched.heads)"),
        "other-endpoint": ("level6-short-tally-gap(input, indexed, position, chosen.at)",
                           "level6-short-tally-gap(input, indexed, position, end)"),
        "wrong-count": local("precode.items, precode.num-items, precode.codewords, extra-bits, 0u64",
                        "precode.items, precode.num-litlen-syms, precode.codewords, extra-bits, 0u64"),
        "skipped-width": local("permutation, precode.num-explicit-lens, 1u64, first.bitbuf,",
                          "permutation, precode.num-explicit-lens, 2u64, first.bitbuf,"),
        "future-head": ("ordinal := bits/wrapping-add(position, 1u64)",
                        "ordinal := bits/wrapping-add(position, 2u64)"),
        "wrong-lookahead": ("stride := (look? | true => 3u64 | false => 1u64)",
                            "stride := (look? | true => 2u64 | false => 1u64)"),
        "old-tokens": ("level6-short-probe-window(input, counted, next, advance, end)",
                       "level6-short-probe-window(input, counted, tokens, advance, end)"),
        "wrong-position": ("at: position + delta, score: bt-saturating-sub",
                           "at: position + 3u64, score: bt-saturating-sub"),
        "bad-length": ("length := bits/shift-right-wrap(packed, 11u64)",
                       "length := bits/shift-right-wrap(packed, 10u64)"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert not original["scope_gaps"] and not original["stale"]
    assert original["reads"] == [0, 0]
    assert original["headers"] == [510, 615]
    for case in ("wrong-count", "skipped-width"):
        assert results[case]["headers"] == [615] and not results[case]["scope_gaps"]
    assert not original["absent_output"] and not original["absent_tally"]
    for case in ("old-header", "old-list"):
        assert "SequenceAppendLeBytes" in results[case]["absent_output"]
        assert not results[case]["stale"]
    assert results["other-endpoint"]["stale"]
    for case in ("future-head", "wrong-lookahead", "old-tokens", "wrong-position", "bad-length"):
        assert {408, 409}.issubset(results[case]["scope_gaps"])
        assert results[case]["stale"] and all(results[case]["reads"])


if __name__ == "__main__":
    main()
