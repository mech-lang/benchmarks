"""Carry the already matched width through the medium predecessor scan."""

from argparse import ArgumentParser
from pathlib import Path


REFINE = """// A prefix record below eight already exceeded the search floor.
// Wider records give the proven start of the checked extension.
level6-medium-resolved-probe-refine(input<[u8]>, position<u64>, maximum<u64>, found<u64>, best<u64>, result<u64>) => (out<u64>) :=
  ordinal := bits/and(found, 65535u64)
  matched := bits/shift-right-wrap(found, 24u64)
  prior := bits/wrapping-sub(ordinal, 1u64)
  distance := bits/wrapping-sub(position, prior)
  out := (matched < 8u64?
    | true => bits/or(bits/shift-left-wrap(matched, 16u64), distance)
    | false => level6-medium-refine-extended(input, position, prior, maximum, matched, best, result, distance)).

level6-medium-refine-extended(input<[u8]>, position<u64>, prior<u64>, maximum<u64>, matched<u64>, best<u64>, result<u64>, distance<u64>) => (out<u64>) :=
  length := extend-length(input, position, prior, matched, maximum)
  out := (length > best?
    | true => bits/or(bits/shift-left-wrap(length, 16u64), distance)
    | false => result).

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    source = args.origin.read_text()
    before = "  width := (difference == 0u64? | true => 8u64 | false => bits/shift-right-wrap(bits/trailing-zeros(difference), 3u64))"
    assert source.count(before) == 1
    source = source.replace(before, "  width := bits/shift-right-wrap(bits/trailing-zeros(difference), 3u64)")
    helper_start = source.index("level6-medium-eligible-ending(history<")
    helper_end = source.index("level6-medium-wide-candidate(history<", helper_start)
    ending = source[helper_start:helper_end]
    old = "| true => level6-reference-found(node, attempts)"
    assert ending.count(old) == 1
    ending = ending.replace(old, "| true => level6-medium-ending-record(node, attempts, tail)")
    record = """// Overlapping words prove a continuous prefix through tail + 4.
// An ending word that starts later still proves the first eight bytes.
level6-medium-ending-record(node<u64>, attempts<u64>, tail<u64>) => (out<u64>) :=
  matched := (tail <= 8u64? | true => bits/wrapping-add(tail, 4u64) | false => 8u64)
  lead := bits/shift-left-wrap(matched, 24u64)
  out := bits/or(lead, level6-reference-found(node, attempts)).

"""
    source = source[:helper_start] + record + ending + source[helper_end:]
    start = source.index("level6-medium-resolved-probe-refine(input<")
    stop = source.index("level6-medium-probe-position(history<", start)
    args.destination.write_text(source[:start] + REFINE + source[stop:])


if __name__ == "__main__":
    main()
