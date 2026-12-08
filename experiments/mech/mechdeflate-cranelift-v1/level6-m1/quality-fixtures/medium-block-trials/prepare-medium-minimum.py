"""Certify the reference minimum-match floor from a short ASCII prefix."""

from pathlib import Path
import sys


origin, destination = map(Path, sys.argv[1:])
source = origin.read_text()
helpers = """// The clamped reference minimum is four as soon as 45 distinct
// bytes have appeared. More input can only grow that distinct set.
level6-minimum-ascii(input<[u8]>, position<u64>, stop<u64>, low<u64>, high<u64>, count<u64>) => (out<bool>) :=
  more := position < stop && count < 45u64
  symbol := (more? | true => byte-readable(input, position) | false => 128u64)
  ascii := symbol < 128u64
  first := symbol < 64u64
  bit := bits/shift-left-wrap(1u64, symbol)
  next-low := (first? | true => bits/or(low, bit) | false => low)
  next-high := (first? | true => high | false => bits/or(high, bit))
  fresh := next-low != low || next-high != high
  next-count := (fresh? | true => count + 1u64 | false => count)
  out := ((more && ascii)?
    | true => level6-minimum-ascii(input, position + 1u64, stop, next-low, next-high, next-count)
    | false => count >= 45u64).

level6-initial-minimum(input<[u8]>, begin<u64>, count<u64>) => (out<u64>) :=
  known := (count < 512u64?
    | true => true
    | false => level6-minimum-ascii(input, begin, begin + 256u64, 0u64, 0u64, 0u64))
  out := (known? | true => 4u64 | false => level6-four-byte-minimum(optimal-minimum-match(input, begin, count))).

"""
marker = 'level6-reference-blocks(input<[u8]>'
old = 'level6-four-byte-minimum(optimal-minimum-match(input, begin, stop - begin))'
assert source.count(marker) == source.count(old) == 1
source = source.replace(marker, helpers + marker)
destination.write_text(source.replace(old, 'level6-initial-minimum(input, begin, stop - begin)'))
