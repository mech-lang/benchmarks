"""Gather both literal observation classes in each packed tally scan."""

from argparse import ArgumentParser
from pathlib import Path
import re


PACKED = """// Each halfword accumulates one parity. Its sum cannot exceed the
// 65,535-byte medium route, so the even class cannot carry into the odd.
level6-medium-observation-pair(history<ROW>, position<u64>, stop<u64>, total<u64>) => (out<u64>) :=
  more := position < stop
  slot := bits/wrapping-add(position, 1u64)
  word := (more? | true => level6-medium-load-tallies(history, slot) | false => 0u64)
  pair := bits/wrapping-add(bits/and(word, 4294967295u64), bits/shift-right-wrap(word, 32u64))
  out := (more?
    | true => level6-medium-observation-pair(history, bits/wrapping-add(position, 4u64), stop, bits/wrapping-add(total, pair))
    | false => total).

level6-medium-empty-observations() => (out<[u32]:1,10>) :=
  out := [0u32 | i <- 0u64..=9u64].

level6-medium-observations(history<ROW>) => (out<[u32]:1,10>) :=
  a := level6-medium-observation-pair(history, 0u64, 64u64, 0u64)
  b := level6-medium-observation-pair(history, 64u64, 128u64, 0u64)
  c := level6-medium-observation-pair(history, 128u64, 192u64, 0u64)
  d := level6-medium-observation-pair(history, 192u64, 256u64, 0u64)
  short := level6-medium-class-total(history, 257u64, 263u64, 1u64, 0u64)
  long := level6-medium-class-total(history, 263u64, 286u64, 1u64, 0u64)
  ~row := level6-medium-empty-observations()
  row[1u64] = bt-narrow32(bits/and(a, 65535u64))
  row[2u64] = bt-narrow32(bits/shift-right-wrap(a, 16u64))
  row[3u64] = bt-narrow32(bits/and(b, 65535u64))
  row[4u64] = bt-narrow32(bits/shift-right-wrap(b, 16u64))
  row[5u64] = bt-narrow32(bits/and(c, 65535u64))
  row[6u64] = bt-narrow32(bits/shift-right-wrap(c, 16u64))
  row[7u64] = bt-narrow32(bits/and(d, 65535u64))
  row[8u64] = bt-narrow32(bits/shift-right-wrap(d, 16u64))
  row[9u64] = short
  row[10u64] = long
  out := row.

"""


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("origin", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-medium-class(history<")
    end = source.index("// Observations and the current match floor", start)
    geometry = re.match(r"level6-medium-class\(history<([^>]+)>", source[start:])[1]
    begin = source.index("level6-medium-block(history<", end)
    stop = source.index("level6-compress-medium(input<", begin)
    block = source[begin:stop].replace("old<[u32]>", "old<[u32]:1,10>")
    block = block.replace("  old := [0u32 | i <- 0u64..=9u64]",
                          "  old := level6-medium-empty-observations()")
    args.destination.write_text(source[:start] + PACKED.replace("ROW", geometry) + source[end:begin] + block + source[stop:])


if __name__ == "__main__":
    main()
