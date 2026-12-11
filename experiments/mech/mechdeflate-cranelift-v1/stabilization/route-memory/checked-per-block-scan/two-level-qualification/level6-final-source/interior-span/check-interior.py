"""Verify the returned interior and the two independent screening extents."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    return {"uncovered_loops": sorted(x["scope"] for x in actions["uncovered"]
                                       if x["operation"] == "Latch" and x["scope"] in {259, 266}),
            "interior_reads_missing": sum(item["operation"] == "MatrixScalarAccess"
                                          and item["scope"] in {260, 266} for item in actions["uncovered"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "short-sample": ("bounded := uniform && (end - begin >= 32768u64)",
                         "bounded := uniform && (end - begin >= 511u64)"),
        "short-anchor": ("bounded := uniform && (end - begin >= 32768u64)",
                         "bounded := uniform && (end - begin >= 6u64)"),
        "inclusive-cut": ("end := ((cut < upper)? | true => begin + cut * 8192u64",
                          "end := ((cut <= upper)? | true => begin + cut * 8192u64"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    assert results["original"]["uncovered_loops"] == []
    assert results["original"]["interior_reads_missing"] == 0
    assert results["short-sample"]["uncovered_loops"] == [259]
    for change in ("short-anchor", "inclusive-cut"):
        assert results[change]["uncovered_loops"] == [259, 266]
        assert results[change]["interior_reads_missing"] == 48


if __name__ == "__main__":
    main()
