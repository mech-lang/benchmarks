"""Exercise final stored chunks and their independent empty and short-input arms."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    return {
        "missing_payloads": sorted(item["scope"] for item in actions["uncovered"]
                                   if item["operation"] == "SequenceAppendSublist"),
        "missing_empty_header": [item["site"] for item in actions["uncovered"]
                                 if item["site"] in (2817, 2818)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "empty-header": ("4294901760u64, 4u8", "4294901761u64, 4u8"),
        "unfinished-stream": ("block-write-stored(bytes, 0u64, 0u64, input, 0u64, n, 1u64)",
                              "block-write-stored(bytes, 0u64, 0u64, input, 0u64, n, 0u64)"),
        "unfinished-tiny": ("0u64, length, matched.tokens, frequency, fixed, 1u64)",
                            "0u64, length, matched.tokens, frequency, fixed, 0u64)"),
        "unfinished-short": ("block-store-at(bytes, 0u64, 0u64, input, 0u64, end, 1u64)",
                             "block-store-at(bytes, 0u64, 0u64, input, 0u64, end, 0u64)"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert not original["missing_empty_header"]
    assert results["empty-header"]["missing_empty_header"] == [2817, 2818]
    assert 34 not in original["missing_payloads"]
    assert 34 in results["unfinished-stream"]["missing_payloads"]
    for case, scope in (("unfinished-tiny", 73), ("unfinished-short", 508)):
        assert scope not in original["missing_payloads"]
        assert set(results[case]["missing_payloads"]) == set(original["missing_payloads"]) | {scope}


if __name__ == "__main__":
    main()
