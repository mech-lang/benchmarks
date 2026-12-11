"""Check the repeated and periodic match intervals and filtered token builder."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    return {
        "missing_token_ranges": [r["scope"] for r in actions["uncovered"]
                                 if r["operation"] == "PrepareU64Range" and r["scope"] in (82, 120)],
        "missing_appends": [r["scope"] for r in actions["uncovered"]
                            if r["operation"] == "SequenceAppend" and r["scope"] in (82, 120)],
        "missing_block_loops": [r["scope"] for r in actions["uncovered"]
                                if r["operation"] == "Latch" and r["scope"] in (82, 83, 120, 121)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "overlapping-token": ("level6-repeated-token(first - begin + i * 258u64, 258u64)",
                              "level6-repeated-token(first - begin + i * 257u64, 258u64)"),
        "period-overrun": ("level6-period-token(first - begin + i * 258u64, 258u64, period)",
                           "level6-period-token(first - begin + i * 258u64, 259u64, period)"),
        "lost-rounding-reserve": ("end - begin < 305000u64", "end - begin < 300100u64"),
        "extra-terminal-token": ("i * 258u64, 258u64) | i <- 0u64..=full, i < full]",
                                 "i * 258u64, 258u64) | i <- 0u64..=full, i <= full]"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert not original["missing_token_ranges"]
    assert not original["missing_appends"]
    assert not original["missing_block_loops"]
    for name, scopes in (("overlapping-token", [82]), ("period-overrun", [120]),
                         ("lost-rounding-reserve", [82, 120]), ("extra-terminal-token", [82])):
        assert results[name]["missing_token_ranges"] == scopes
        assert results[name]["missing_appends"] == scopes


if __name__ == "__main__":
    main()
