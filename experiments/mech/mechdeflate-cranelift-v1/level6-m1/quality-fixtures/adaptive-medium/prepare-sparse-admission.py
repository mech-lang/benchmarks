"""Use adaptive block parsing when literal samples occupy disjoint bands."""

from argparse import ArgumentParser
from pathlib import Path


ADMISSION = """// A change in the high bits of all sampled literals is visible to
// the adaptive block splitter even when the two alphabets have equal
// cardinality. Dispatch both sides through the ordinary parser.
level6-literal-band(input<[u8]>, position<u64>, stop<u64>, band<u64>) => (out<bool>) :=
  out := (position < stop?
    | true => (bits/and(bits/xor(word-readable(input, position), band), 13889313184910721216u64) == 0u64?
      | true => level6-literal-band(input, bits/wrapping-add(position, 8u64), stop, band)
      | false => false)
    | false => true).

level6-literal-band-change(input<[u8]>, length<u64>) => (out<bool>) :=
  mask := 192u64
  first := bits/and(byte-readable(input, 0u64), mask)
  tail := bits/wrapping-sub(length, 512u64)
  last := bits/and(byte-readable(input, tail), mask)
  out := (first != last?
    | true => (level6-literal-band(input, 0u64, 512u64, bits/wrapping-mul(first, 72340172838076673u64))?
      | true => level6-literal-band(input, tail, length, bits/wrapping-mul(last, 72340172838076673u64))
      | false => false)
    | false => false).

"""


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("origin", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--include-single-blocks", action="store_true")
    args = parser.parse_args()
    source = args.origin.read_text()
    marker = "deflate-compress-level6-into(input<[u8]>, output<[u8]>) =>"
    source = once(source, marker, ADMISSION + marker)
    admission = "sparse-admitted" if args.include_single_blocks else "sparse-admitted && length >= 10000u64"
    source = once(source, "  literals := (sparse? | true => level6-sparse-anchors(input, length) | false => false)",
                  f"""  sparse-admitted := (sparse? | true => level6-sparse-anchors(input, length) | false => false)
  transition := ({admission}?
    | true => level6-literal-band-change(input, length)
    | false => false)
  literals := sparse-admitted && !transition""")
    args.destination.write_text(source)


if __name__ == "__main__":
    main()
