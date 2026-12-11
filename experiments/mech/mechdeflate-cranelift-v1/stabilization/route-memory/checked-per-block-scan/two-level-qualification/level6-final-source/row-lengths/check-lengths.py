"""Check public input lengths at a filtered initializer and a trailing read."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    finished = {}
    for proof in actions["zero_actions"].values():
        value = proof.get("Collection", {})
        if value.get("stage") == "Finish" and value["cursor"] in {516, 619, 625}:
            finished[value["cursor"]] = value["finished"]["extent"]
    return {
        "finished": finished,
        "trailing": sorted(int(site) for site, row in actions["current_rows"].items()
                           if "Trailing" in (row.get("bound") or {})),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "unsafe-subtraction": ("stop := length - 3u64\n  ~empty := [0u16",
                               "stop := length - 65537u64\n  ~empty := [0u16"),
        "short-initializer": ("~empty := [0u16 | i <- 0u64..=stop, i < stop]",
                              "~empty := [0u16 | i <- 0u64..=stop, i + 1u64 < stop]"),
        "unsafe-tail": ("tail := bits/wrapping-sub(length, 512u64)",
                        "tail := bits/wrapping-sub(length, 4097u64)"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert set(original["finished"]) == {516, 619, 625}
    assert all(extent["exact"] == extent["upper"] for extent in original["finished"].values())
    for name in ("unsafe-subtraction", "short-initializer"):
        assert 619 not in results[name]["finished"]
    assert 2492 in original["trailing"] and 2492 not in results["unsafe-tail"]["trailing"]


if __name__ == "__main__":
    main()
