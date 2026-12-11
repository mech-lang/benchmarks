"""Check fresh and deferred probes for the two bounded direct windows."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    return {
        "appends": [r["scope"] for r in actions["uncovered"]
                    if r["scope"] in (36, 361) and r["operation"] == "SequenceAppend"],
        "loads": [sum(r["scope"] == scope and r["operation"] == "MatrixScalarAccess"
                      for r in actions["uncovered"]) for scope in (36, 361)],
        "latches": [r["scope"] for r in actions["uncovered"]
                    if r["scope"] in (36, 361) and r["operation"] == "Latch"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "stale-tokens": ("level6-collect-window(input, step.history, step.tokens,",
                         "level6-collect-window(input, step.history, tokens,"),
        "swapped-fields": ("level6-period-token(at, match.length, match.distance)",
                           "level6-period-token(at, match.distance, match.length)"),
        "short-history": ("level6-index-through(next, input, position + 1u64, stop,",
                          "level6-index-through(next, input, position + 2u64, stop,"),
        "wrong-width": ("end, end, length, length, 10u64, length, false)",
                        "end, end, length, length, 11u64, length, false)"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert not original["appends"] and not original["latches"]
    assert original["loads"] == [0, 0]
    for case in changes:
        affected = [361] if case == "wrong-width" else [36, 361]
        assert results[case]["appends"] == results[case]["latches"] == affected
        assert all((count > 0) == (scope in affected)
                   for scope, count in zip((36, 361), results[case]["loads"]))


if __name__ == "__main__":
    main()
