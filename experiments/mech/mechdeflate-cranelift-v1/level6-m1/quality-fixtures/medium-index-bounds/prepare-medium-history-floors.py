"""Expose the fixed writable row's checked length and index bounds."""

from argparse import ArgumentParser
from pathlib import Path
import re


FLOORS = (
    "reverse-index", "reverse-tail", "seek", "lazy", "parse", "eligible-prefix",
    "eligible-ending", "wide-walk", "linear-probe", "tally-tail",
)


def relocate(section):
    # For an input shorter than 10,000 bytes, every live ordinal fits
    # before the hash heads. Place tallies first so an independently
    # bounded index for either row region also fits the whole allocation.
    head = "  successor := bt-word16(history[bucket])"
    assert section.count(head) == 1
    section = section.replace(head, """  head := bits/wrapping-add(10321u64, bits/and(bucket, 65535u64))
  successor := bt-word16(history[head])""")
    assert section.count("indexed[bucket] =") == 1
    section = section.replace("indexed[bucket] =", "indexed[head] =")
    key = "  bucket := bits/wrapping-add(lz-hash(key, 16u64), 1u64)"
    assert section.count(key) == 1
    section = section.replace(key, "  bucket := lz-hash(key, 16u64)")
    seed = "level6-medium-reverse-insert(history, 0u64, 1u64)"
    assert section.count(seed) == 1
    section = section.replace(seed, "level6-medium-reverse-insert(history, 0u64, 0u64)")
    section, links = re.subn(
        r"bits/wrapping-add\(65537u64, ([a-z-]+)\)",
        r"bits/wrapping-add(321u64, bits/and(\1, 65535u64))", section)
    section, positions = re.subn(
        r"bits/wrapping-add\(65538u64, ([a-z-]+)\)",
        r"bits/wrapping-add(322u64, bits/and(\1, 16383u64))", section)
    assert links >= 2 and positions >= 1
    count = "bits/wrapping-add(75537u64, symbol)"
    assert section.count(count) == 1
    section = section.replace(count, "bits/wrapping-add(1u64, bits/and(symbol, 511u64))")
    total = "bits/wrapping-add(bits/wrapping-add(75537u64, freq-start), sym)"
    assert section.count(total) == 1
    section = section.replace(total, "bits/wrapping-add(1u64, bits/and(bits/wrapping-add(freq-start, sym), 511u64))")
    return section.replace("""// After the 65,536 bucket heads, reserve a cell for ordinal zero.
// An empty bucket can write to that cell without a branch. Only the
// positive-ordinal cells are read during the parse.""",
        """// The row stores 320 tallies, 10,000 predecessor cells including
// ordinal zero, and 65,536 bucket heads. All live positions fit before
// the heads. Empty buckets write to the unused ordinal-zero cell.""")


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("mode", choices=("assertions", "relocated", "combined"))
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index("// One contiguous input below 10,000 bytes")
    stop = source.index("// A distance occupies one halfword.", start)
    section = source[start:stop]
    if args.mode != "assertions":
        section = relocate(section)
    if args.mode != "relocated":
        for name in FLOORS:
            expression = rf"^(level6-medium-{name}\(history<\[u16\]:1,75856>[^\n]*\n)"
            section = re.sub(expression, r"\1  history-span! := sequence/length(history) >= 75856u64\n",
                             section, flags=re.MULTILINE)
    args.destination.write_text(source[:start] + section + source[stop:])


if __name__ == "__main__":
    main()
