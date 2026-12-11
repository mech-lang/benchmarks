"""Check the main codebook and clipped current byte loads on short streams."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    missing = actions["uncovered"]
    return {
        "extensions": [site for site, proof in actions["current_rows"].items()
                       if "Extension" in (proof.get("bound") or {}) and 41963 < int(site) < 50127],
        "absent_codes": [r["site"] for r in missing if r["operation"] == "MatrixScalarAccess"
                         and r["scope"] in (76, 77, 78, 79, 80, 81)],
        "reads": [sum("Remaining" in (v["bound"] or {}) and low < int(site) < high
                      for site, v in actions["current_rows"].items())
                  for low, high in ((41976, 43957), (43957, 49653))],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "wrong-length": ("level6-short-base-gain[bits/wrapping-add(length, 1u64)]",
                         "level6-short-base-gain[bits/wrapping-add(length, 2u64)]"),
        "underwidth": ("available >= 8u64?\n    | true => level6-short-probe-wide(",
                       "available >= 7u64?\n    | true => level6-short-probe-wide("),
        "stale-position": ("available := bt-saturating-sub(end, at)\n  out := (available >= 8u64?",
                           "available := bt-saturating-sub(end, 0u64)\n  out := (available >= 8u64?"),
        "short-codebook": ("fixed := sequence/reserve(deflate-fixed-main-codewords, 0u64)\n  history := [0u64 | i <- 0u64..=1023u64]",
                           "fixed := sequence/reserve([1u32 2u32], 0u64)\n  history := [0u64 | i <- 0u64..=1023u64]"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert not original["absent_codes"] and all(original["reads"])
    assert len(original["extensions"]) == 16 and not results["wrong-length"]["extensions"]
    assert results["short-codebook"]["absent_codes"]
    for case in ("underwidth", "stale-position"):
        assert all(new < old for new, old in zip(results[case]["reads"], original["reads"]))


if __name__ == "__main__":
    main()
