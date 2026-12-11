"""Check rank and payload transport through tagged predecessor searches."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    parents = (282, 288, 297, 304, 313)
    return {
        "cursor": "442" in actions["adaptive_cursors"],
        "cursor_loads": sum("Adaptive" in (v.get("bound") or {}) for v in actions["current_rows"].values()),
        "walks": {i: {int(j): w["transitions"] for j, w in proof["nested"].items()}
                  for i in parents if (proof := actions["attempts"].get(str(i)))},
        "missing_latches": [r["scope"] for r in actions["uncovered"] if r["operation"] == "Latch"
                    and any(r["scope"] in (parent, parent + 1, parent + 2) for parent in parents)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "zero-stride": ("advance := (quad? | true => 4u64 | false => 1u64)",
                        "advance := (quad? | true => 4u64 | false => 0u64)"),
        "short-width": ("stop - position >= 4u64 && available >= 11u64",
                        "stop - position >= 4u64 && available >= 7u64"),
        "prefix-stall": (":Check(next, bits/wrapping-sub(attempts, 1u64))",
                         ":Check(next, bits/wrapping-sub(attempts, 0u64))"),
        "suffix-stall": (":Read(next, bits/wrapping-sub(attempts, 1u64))",
                         ":Read(next, bits/wrapping-sub(attempts, 0u64))"),
        "early-retry": ("result < nice && found >= 131072u64",
                        "result < nice && found >= 65536u64"),
        "wrong-carry": ("} -> :Choose(distance, attempts, prior, next, ending)",
                        "} -> :Choose(distance, distance, prior, next, ending)"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    parents = (282, 288, 297, 304, 313)
    assert not original["missing_latches"]
    assert original["walks"] == {p: {p + 1: 2, p + 2: 1} for p in parents}
    assert original["cursor"] and original["cursor_loads"] == 23
    assert not results["zero-stride"]["cursor"] and results["zero-stride"]["cursor_loads"] == 0
    assert results["short-width"]["cursor"] and results["short-width"]["cursor_loads"] == 22
    for case in ("prefix-stall", "suffix-stall", "early-retry", "wrong-carry"):
        assert not results[case]["walks"]
        assert len(results[case]["missing_latches"]) == 15


if __name__ == "__main__":
    main()
