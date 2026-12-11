"""Check that an adaptive single block measures, writes and returns its own tokens."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    missing = actions["uncovered"]
    return {
        "counts": [r["scope"] for r in missing if r["operation"] == "Latch" and r["scope"] in (45, 46)],
        "writer": [r["scope"] for r in missing
                   if r["operation"] == "SequenceAppendLeBytes" and r["scope"] in (78, 80)],
        "optional": any(r["operation"] == "SequenceAppend" and r["scope"] is None
                        and 8170 <= r["site"] < 8190 for r in missing),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "old-count": ("initial, 0u64, 0u64, length, 0u64, sequence/length(matched.tokens))",
                      "initial, 0u64, 0u64, length, 0u64, sequence/length(tokens))"),
        "old-stream": ("0u64, length, matched.tokens, frequency, fixed, 1u64)",
                       "0u64, length, tokens, frequency, fixed, 1u64)"),
        "old-final": ("sequence/append(stream.bytes, huff-byte(stream.bitbuf)) | false => stream.bytes).\n\n<level6-span>",
                      "sequence/append(bytes, huff-byte(stream.bitbuf)) | false => stream.bytes).\n\n<level6-span>"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert not original["counts"] and not original["writer"] and not original["optional"]
    assert results["old-count"]["counts"] == [45, 46]
    for case in ("old-stream", "old-final"):
        assert set(results[case]["writer"]) == {78, 80}
        assert results[case]["optional"] and not results[case]["counts"]


if __name__ == "__main__":
    main()
