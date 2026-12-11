"""Check the suffix scan and parent-dependent period bounds."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    return {
        "suffixes": {k: v["terminal"] for k, v in actions["suffixes"].items()},
        "borrowed": sum("BorrowedWindow" in (v.get("bound") or {}) for v in actions["current_rows"].values()),
        "period_strides": {k: v["active"] for k, v in actions["strides"].items() if k in {"22", "23"}},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "restart-byte-comparison": ("| false => extend-tail(input, str-at, match-at, length, maximum)",
                                    "| false => extend-tail(input, str-at, match-at, 0u64, maximum)"),
        "nonzero-fallback": ("level6-find-reference-period(input, word-readable(input, 0u64), length, 2u64)\n    | false => 0u64",
                             "level6-find-reference-period(input, word-readable(input, 0u64), length, 2u64)\n    | false => 1u64"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    control = results["original"]
    assert control["suffixes"]["16"] == 17
    assert control["period_strides"] == {"22": 64, "23": 64}
    assert "16" not in results["restart-byte-comparison"]["suffixes"]
    assert results["nonzero-fallback"]["borrowed"] < control["borrowed"]


if __name__ == "__main__":
    main()
