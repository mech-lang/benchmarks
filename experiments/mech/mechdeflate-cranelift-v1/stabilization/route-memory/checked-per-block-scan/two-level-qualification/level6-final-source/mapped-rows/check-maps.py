"""Validate mapped collection lifetimes, block masks and nested sparse guards."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    maps = actions["mapped_actions"]
    return {
        "maps": {row["MappedElement"]["cursor"]: row["MappedElement"]["input"]["extent"]["minimum"]
                 for row in maps.values() if "MappedElement" in row},
        "uncovered": actions["uncovered_by_operation"],
        "uncovered_loops": sorted(x["scope"] for x in actions["uncovered"] if x["operation"] == "Latch"),
        "uncovered_history": sum(x["scope"] in {279, 296, 312} and x["operation"].startswith("Matrix")
                                 for x in actions["uncovered"]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "wider-head-slot": ("bits/wrapping-add(65537u64, lz-hash(triple, 15u64))",
                            "bits/wrapping-add(65537u64, lz-hash(triple, 16u64))"),
        "missing-upper-bound": ("sparse := ((length >= 4096u64 && length <= 65535u64 && !stored",
                                "sparse := ((length >= 4096u64 && length <= 65536u64 && !stored"),
        "short-reserve": ("level6-sparse-repeats(input, 0u64, length - 131u64)",
                          "level6-sparse-repeats(input, 0u64, length - 130u64)"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert original["maps"] == {278: 98304, 295: 98304, 311: 98304, 624: 65536}
    assert results["wider-head-slot"]["uncovered_history"] > original["uncovered_history"]
    assert {24, 26}.isdisjoint(original["uncovered_loops"])
    for name in ("missing-upper-bound", "short-reserve"):
        assert {24, 26} <= set(results[name]["uncovered_loops"])


if __name__ == "__main__":
    main()
