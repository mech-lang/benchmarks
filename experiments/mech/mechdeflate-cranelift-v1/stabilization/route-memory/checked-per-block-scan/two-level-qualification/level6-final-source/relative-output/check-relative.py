"""Check the current stored and compressed returns of repeated and periodic blocks."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    return {
        "missing_payloads": [r["scope"] for r in actions["uncovered"]
                             if r["operation"] == "SequenceAppendSublist" and r["scope"] in (111, 152)],
        "missing_writes": [r["scope"] for r in actions["uncovered"]
                           if r["operation"] == "SequenceAppendLeBytes"
                           and r["scope"] in (116, 118, 157, 159)],
        "missing_writer_loops": [r["scope"] for r in actions["uncovered"]
                          if r["operation"] == "Latch" and r["scope"] in range(82, 161)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "column-overshoot": ("len<u64> := lengths[bits/wrapping-add(length, 1u64)]",
                             "len<u64> := lengths[bits/wrapping-add(length, 2u64)]"),
        "stale-accumulator": ("level6-write-coded-tokens(step.bytes, step.bitbuf, step.bitcount,",
                              "level6-write-coded-tokens(bytes, step.bitbuf, step.bitcount,"),
        "stale-block": ("level6-reference-repeated-blocks(input, written.bytes, written.bitbuf,",
                        "level6-reference-repeated-blocks(input, bytes, written.bitbuf,"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    assert not original["missing_payloads"] and not original["missing_writes"]
    assert not original["missing_writer_loops"]
    for name in ("column-overshoot", "stale-accumulator"):
        assert results[name]["missing_payloads"] == [111, 152]
        assert set(results[name]["missing_writes"]) == {116, 118, 157, 159}
    assert results["stale-block"]["missing_payloads"] == [111]
    assert set(results["stale-block"]["missing_writes"]) == {116, 118}


if __name__ == "__main__":
    main()
