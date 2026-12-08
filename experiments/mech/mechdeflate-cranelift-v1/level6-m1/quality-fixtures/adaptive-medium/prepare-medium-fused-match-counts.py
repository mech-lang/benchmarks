"""Update both nonoverlapping match tallies through one writable row."""

from argparse import ArgumentParser
from pathlib import Path


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("origin", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    source = args.origin.read_text()
    original = """  first := level6-medium-increment(history, symbol)
  tallied := level6-medium-increment(first, bits/wrapping-add(288u64, slot))"""
    replacement = """  length-index := bits/wrapping-add(1u64, symbol)
  distance-index := bits/wrapping-add(1u64, bits/and(bits/wrapping-add(288u64, slot), 511u64))
  length-count := bt-word16(history[length-index])
  distance-count := bt-word16(history[distance-index])
  ~tallied := history
  tallied[length-index] = bt-narrow16(bits/wrapping-add(length-count, 1u64))
  tallied[distance-index] = bt-narrow16(bits/wrapping-add(distance-count, 1u64))"""
    assert source.count(original) == 1
    args.destination.write_text(source.replace(original, replacement))


if __name__ == "__main__":
    main()
