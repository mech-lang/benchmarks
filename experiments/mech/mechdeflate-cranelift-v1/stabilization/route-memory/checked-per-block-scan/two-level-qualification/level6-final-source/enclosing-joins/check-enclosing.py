"""Check the projected gather bound and the two sources of a captured histogram."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    selectors = actions["alphabets"]["selectors"]
    return {
        "price": [selectors.get(str(i)) for i in (50322, 51729, 53520)],
        "alternate": [selectors.get(str(i)) for i in (50376, 51783, 53574)],
        "captured": [r["site"] for r in actions["uncovered"] if r["scope"] == 125],
        "inputs": [r["value"] for r in actions["current_rows"].get("12500", {})
                   .get("current", {}).get("alternatives", [])],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "wide-symbol": ("symbol := bits/and(bt-word32(key), 1023u64)\n  price := (key != 0u32? | true => level6-short-collect-price",
                        "symbol := bits/and(bt-word32(key), 2047u64)\n  price := (key != 0u32? | true => level6-short-collect-price"),
        "missing-alternative": ("initial)\n  literals := (tail-match? | true => prefix | false => optimal-literal-counts",
                                "initial)\n  literals := (tail-match? | true => sequence/append(prefix, 0u32) | false => optimal-literal-counts"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert all(original["price"]) and original["price"] == original["alternate"]
    assert not original["captured"] and original["inputs"]
    assert not any(results["wide-symbol"]["price"])
    assert results["wide-symbol"]["alternate"] == original["alternate"]
    assert results["missing-alternative"]["captured"] and not results["missing-alternative"]["inputs"]


if __name__ == "__main__":
    main()
