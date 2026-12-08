"""Prove the four-byte match floor from groups of eight ASCII bytes."""

from argparse import ArgumentParser
from pathlib import Path


POPCOUNT = """level6-alphabet-population(word<u64>) => (out<u64>) :=
  pairs := bits/wrapping-sub(word, bits/and(bits/shift-right-wrap(word, 1u64), 6148914691236517205u64))
  nibbles := bits/wrapping-add(bits/and(pairs, 3689348814741910323u64), bits/and(bits/shift-right-wrap(pairs, 2u64), 3689348814741910323u64))
  lanes := bits/and(bits/wrapping-add(nibbles, bits/shift-right-wrap(nibbles, 4u64)), 1085102592571150095u64)
  out := bits/shift-right-wrap(bits/wrapping-mul(lanes, 72340172838076673u64), 56u64).

"""


def group():
    # A masked byte word supplies independent low and high alphabet groups.
    lines = ["level6-alphabet-group(word<u64>, low<u64>, high<u64>) => (out<(u64,u64)>) :="]
    low, high = "low", "high"
    for lane in range(8):
        byte = "word" if lane == 0 else f"bits/shift-right-wrap(word, {8 * lane}u64)"
        symbol, bit, selection = f"byte-{lane}", f"bit-{lane}", f"select-{lane}"
        next_low, next_high = f"low-{lane}", f"high-{lane}"
        lines.extend((
            f"  {symbol} := {byte}",
            f"  {bit} := bits/shift-left-wrap(1u64, {symbol})",
            f"  {selection} := bits/wrapping-sub(0u64, bits/and(bits/shift-right-wrap({symbol}, 6u64), 1u64))",
            f"  {next_low} := bits/or({low}, bits/and({bit}, bits/not({selection})))",
            f"  {next_high} := bits/or({high}, bits/and({bit}, {selection}))",
        ))
        low, high = next_low, next_high
    return "\n".join(lines + [f"  out := ({low}, {high}).", "", ""])


FLOOR = """// This scan is a sufficient proof for the four-byte clamp. If the
// examined bytes include 45 distinct ASCII values, the full census
// cannot lower the clamp. Other inputs use the original census.
level6-minimum-ascii(input<[u8]>, position<u64>, stop<u64>, low<u64>, high<u64>) => (out<bool>) :=
  more := position < stop
  word := (more? | true => word-readable(input, position) | false => 0u64)
  ascii := bits/and(word, 9259542123273814144u64) == 0u64
  (next-low, next-high) := (ascii && more? | true => level6-alphabet-group(word, low, high) | false => (low, high))
  count := bits/wrapping-add(level6-alphabet-population(next-low), level6-alphabet-population(next-high))
  out := (count >= 45u64?
    | true => true
    | false => (ascii && more?
      | true => level6-minimum-ascii(input, bits/wrapping-add(position, 8u64), stop, next-low, next-high)
      | false => false)).

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--all-blocks", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index("// The clamped reference minimum is four")
    end = source.index("level6-initial-minimum(input<", start)
    source = source[:start] + POPCOUNT + group() + FLOOR + source[end:]
    old = "level6-minimum-ascii(input, begin, begin + 256u64, 0u64, 0u64, 0u64)"
    assert source.count(old) == 1
    source = source.replace(old, "level6-minimum-ascii(input, begin, bits/wrapping-add(begin, 256u64), 0u64, 0u64)")
    if args.all_blocks:
        old = "  minimum := level6-four-byte-minimum(optimal-minimum-match(input, begin, stop - begin))"
        assert source.count(old) == 2
        source = source.replace(old, "  minimum := level6-initial-minimum(input, begin, stop - begin)")
    args.destination.write_text(source)


if __name__ == "__main__":
    main()
