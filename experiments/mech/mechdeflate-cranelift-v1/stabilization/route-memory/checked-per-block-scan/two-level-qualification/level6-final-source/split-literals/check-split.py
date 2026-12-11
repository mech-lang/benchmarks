"""Check literal accumulator choices, input and codebook reads, and the returned row."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    return {
        "missing_appends": sorted(item["site"] for item in actions["uncovered"]
                                  if item["scope"] == 203 and item["operation"] == "SequenceAppendLeBytes"),
        "missing_reads": sorted(item["site"] for item in actions["uncovered"]
                                if item["scope"] == 203 and item["operation"] == "MatrixScalarAccess"),
        "missing_payloads": sorted(item["scope"] for item in actions["uncovered"]
                                   if item["operation"] == "SequenceAppendSublist"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "wrong-gap": ("one := bits/wrapping-sub(end, position) == 1u64",
                      "one := bits/wrapping-sub(end, position) == 2u64"),
        "wrong-width": ("bits/shift-left-wrap(code, used)", "bits/shift-left-wrap(code, width)"),
        "stale-row": ("level6-accumulate(literals.bytes, literals.bitbuf, literals.bitcount, code, width)",
                      "level6-accumulate(bytes, literals.bitbuf, literals.bitcount, code, width)"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert not original["missing_appends"] and not original["missing_reads"]
    assert 196 not in original["missing_payloads"]
    for name in changes:
        assert len(results[name]["missing_appends"]) == 4
        assert results[name]["missing_reads"]
        assert 196 in results[name]["missing_payloads"]
        assert 34 not in results[name]["missing_payloads"]


if __name__ == "__main__":
    main()
