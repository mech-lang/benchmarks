"""Check grid partitions and the associated bounded allocation requests."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    sites = actions["uncovered"]
    return {
        "stops": [r["scope"] for r in sites if r["operation"] == "Latch"
                  and r["scope"] in (359, 370, 371, 398, 403, 404, 405, 406)],
        "capacity": len([r for r in sites if r["operation"] == "SequenceWithCapacity"]),
        "tokens": sum(r["operation"] == "SequenceLength" and 38000 <= r["site"] < 41000 for r in sites),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "bypass-ready": ("{begin: 0u64, end: 0u64, ready: false}",
                         "{begin: 0u64, end: 0u64, ready: true}"),
        "reversed-range": ("first.bitcount, input, begin, end, 0u64)",
                           "first.bitcount, input, end, begin, 0u64)"),
        "wrong-reservation": ("suffix-tokens := sequence/with-capacity(0u64, (length - end) / 4u64)",
                              "suffix-tokens := sequence/with-capacity(0u64, (end - length) / 4u64)"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert not original["stops"] and not original["capacity"] and not original["tokens"]
    for case in ("bypass-ready", "reversed-range"):
        assert {359, 370, 371, 398}.issubset(results[case]["stops"])
        assert results[case]["capacity"] == 2
    assert results["wrong-reservation"]["capacity"] == 1


if __name__ == "__main__":
    main()
