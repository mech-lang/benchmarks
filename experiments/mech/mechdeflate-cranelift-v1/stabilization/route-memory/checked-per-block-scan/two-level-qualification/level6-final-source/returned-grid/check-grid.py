"""Check inclusive cut, sampled width and bisection grid errors separately."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    return {"checked_tiles": sorted(int(i) for i in actions["tiles"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "undersized-window": ("upper := (limit - begin - 512u64) / 8192u64 + 1u64",
                              "upper := (limit - begin - 511u64) / 8192u64 + 1u64"),
        "wrong-grid": ("center := (more? | true => level6-uniform-sample(input, begin + midpoint * 8192u64",
                       "center := (more? | true => level6-uniform-sample(input, begin + midpoint * 8193u64"),
        "inclusive-cut": ("end := ((cut < upper)? | true => begin + cut * 8192u64",
                          "end := ((cut <= upper)? | true => begin + cut * 8192u64"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    baseline = set(results["original"]["checked_tiles"])
    assert {215, 221, 227, 232, 242, 248, 254} <= baseline
    assert {215, 221, 227}.isdisjoint(results["undersized-window"]["checked_tiles"])
    assert {221, 227, 248, 254}.isdisjoint(results["wrong-grid"]["checked_tiles"])
    assert 215 in results["wrong-grid"]["checked_tiles"]
    assert {232, 242, 248, 254}.isdisjoint(results["inclusive-cut"]["checked_tiles"])


if __name__ == "__main__":
    main()
