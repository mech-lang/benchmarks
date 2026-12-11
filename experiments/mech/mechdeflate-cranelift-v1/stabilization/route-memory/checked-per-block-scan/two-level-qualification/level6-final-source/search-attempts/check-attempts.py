"""Check attempt counts carried by local and nested dictionary searches."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    return {
        "searches": {int(i): [v["initial"], sorted(map(int, v["nested"]))]
                     for i, v in actions["attempts"].items() if int(i) in (528, 533, 537, 542, 638, 645)},
        "missing_latches": [r["scope"] for r in actions["uncovered"] if r["operation"] == "Latch"
                    and r["scope"] in (528, 529, 530, 533, 537, 538, 539, 542, 638, 639, 640, 645, 646, 647)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "stalled-outer": ("next, cutoff, bits/wrapping-sub(remaining, 1u64), match",
                          "next, cutoff, bits/wrapping-sub(remaining, 0u64), match"),
        "stalled-inner": ("required, next, cutoff, bits/wrapping-sub(attempts, 1u64)",
                          "required, next, cutoff, bits/wrapping-sub(attempts, 0u64)"),
        "shifted-counter": ("bits/or(bits/shift-left-wrap(attempts, 16u64), node).",
                            "bits/or(bits/shift-left-wrap(attempts, 15u64), node)."),
        "stale-walk": ("next, cutoff, bits/wrapping-sub(attempts, 1u64), better, offset)",
                       "next, cutoff, bits/wrapping-sub(attempts, 0u64), better, offset)"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert not original["missing_latches"]
    # The zero outer decrement still leaves a local eight-bit upper
    # bound on the inner counts. Its enclosing retries have no rank.
    assert set(results["stalled-outer"]["missing_latches"]) == {528, 537}
    assert set(results["stalled-inner"]["missing_latches"]) == {528, 529, 530, 537, 538, 539}
    for case in ("stalled-outer", "stalled-inner"):
        assert set(results[case]["searches"]) == {638, 645}
    assert {638, 645}.issubset(results["shifted-counter"]["missing_latches"])
    assert set(results["stale-walk"]["missing_latches"]) == {533, 542}


if __name__ == "__main__":
    main()
