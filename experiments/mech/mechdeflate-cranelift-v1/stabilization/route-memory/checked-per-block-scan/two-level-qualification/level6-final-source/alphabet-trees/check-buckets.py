"""Check the short and medium alphabet partitions, prefix counts and stride bounds."""
import argparse
from pathlib import Path
import runpy


def facts(actions):
    alpha = actions["alphabets"]
    tables = alpha["tables"]
    return {
        "partitions": sorted(map(int, alpha["partitions"])),
        "sorted": sorted(map(int, alpha["sorted"])),
        "trees": sorted(int(k) for k, result in tables["trees"].items() if "Ok" in result),
        "lengths": sorted(map(int, tables["lengths"])),
        "starts": sorted(map(int, tables["starts"])),
        "widths": sorted(map(int, tables["widths"])),
        "class_totals": {scope: actions["strides"][scope]["active"]
                         for scope in ("319", "320", "321", "524", "545", "546", "547", "651", "652", "653")
                         if scope in actions["strides"]},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "compiler", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    changes = {
        "insertion-stall": ("move := prior > key", "move := prior >= key"),
        "shifted-link": ("state[bits/wrapping-add(node, 352u64)]", "state[bits/wrapping-add(node, 353u64)]"),
        "lost-high-count": ("count: low.count + placed.high", "count: low.count + 0u64"),
        "wrong-width-base": ("huff-set32(entries, bits/wrapping-add(base, symbol), entry)",
                             "huff-set32(entries, bits/wrapping-add(width, symbol), entry)"),
        "changing-stride": ("class-total(freqs, position + stride, stop, stride, total",
                            "class-total(freqs, position + stride, stop, 0u64, total"),
    }
    helper = runpy.run_path(str(Path(__file__).resolve().parent.parent / "check-writer.py"))
    results = helper["run_cases"](args, changes, facts)
    original = results["original"]
    for field in ("partitions", "sorted", "trees", "lengths", "starts", "widths"):
        assert len(original[field]) == 6, field
    assert not results["insertion-stall"]["partitions"]
    assert not results["shifted-link"]["sorted"]
    assert not results["lost-high-count"]["trees"]
    assert not results["wrong-width-base"]["widths"]
    assert len(original["class_totals"]) == 10
    assert set(results["changing-stride"]["class_totals"]) == {"524", "545", "546", "547"}


if __name__ == "__main__":
    main()
