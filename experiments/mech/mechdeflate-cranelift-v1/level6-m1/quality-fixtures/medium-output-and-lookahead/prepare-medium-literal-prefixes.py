"""Emit a lone literal and its following match together on bounded blocks."""

from argparse import ArgumentParser
from pathlib import Path
import re


HELPER = """// Within a medium block, one literal and a match fit in one bit word.
// Literal and match length codes use at most 14 Huffman bits, with up
// to five extra length bits. A distance uses at most 15 Huffman bits
// and 12 extra bits. The combined width is therefore at most 60.
level6-medium-prefix-match(bytes<[u8]>, bitbuf<u64>, bitcount<u64>, input<[u8]>, position<u64>, end<u64>, words<[u32]>, code<u64>, width<u64>) => (out<path-written>) :=
  gap := bits/wrapping-sub(end, position)
  out := (gap?
    | 0u64 => level6-accumulate(bytes, bitbuf, bitcount, code, width)
    | 1u64 => level6-medium-prefix-one(bytes, bitbuf, bitcount, input, position, words, code, width)
@TWO@    | larger => level6-medium-prefix-run(bytes, bitbuf, bitcount, input, position, bits/wrapping-add(position, larger), words, code, width)).

level6-medium-prefix-one(bytes<[u8]>, bitbuf<u64>, bitcount<u64>, input<[u8]>, position<u64>, words<[u32]>, code<u64>, width<u64>) => (out<path-written>) :=
  (literal, prefix) := level6-symbol-bits(byte-readable(input, position), words)
  combined := bits/or(literal, bits/shift-left-wrap(code, prefix))
  out := level6-accumulate(bytes, bitbuf, bitcount, combined, bits/wrapping-add(prefix, width)).

level6-medium-prefix-run(bytes<[u8]>, bitbuf<u64>, bitcount<u64>, input<[u8]>, position<u64>, end<u64>, words<[u32]>, code<u64>, width<u64>) => (out<path-written>) :=
  partial := level6-write-literal-run(bytes, bitbuf, bitcount, input, position, end, words)
  out := level6-accumulate(partial.bytes, partial.bitbuf, partial.bitcount, code, width).

"""


TWO = """level6-medium-prefix-two(bytes<[u8]>, bitbuf<u64>, bitcount<u64>, input<[u8]>, position<u64>, words<[u32]>, code<u64>, width<u64>) => (out<path-written>) :=
  (literal, prefix) := level6-literal-tail(input, position, 2u64, words)
  total := bits/wrapping-add(prefix, width)
  out := (total <= 63u64?
    | true => level6-accumulate(bytes, bitbuf, bitcount, bits/or(literal, bits/shift-left-wrap(code, prefix)), total)
    | false => level6-join-write-separate({bytes: bytes, bitbuf: bitbuf, bitcount: bitcount}, literal, prefix, code, width)).

level6-join-write-separate(earlier<path-written>, literals<u64>, length<u64>, code<u64>, width<u64>) => (out<path-written>) :=
  prefix := level6-accumulate(earlier.bytes, earlier.bitbuf, earlier.bitcount, literals, length)
  out := level6-accumulate(prefix.bytes, prefix.bitbuf, prefix.bitcount, code, width).

"""


def definition(text, name):
    return re.search(rf"^{name}\([^\n]+\n.+?(?=\n\n)", text, re.M | re.S)[0]


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--pair", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    custom = "level6-medium-write-tokens"
    has_cached_writer = custom + "(" in source
    before = definition(source, custom if has_cached_writer else "level6-write-tokens")
    writer = before if has_cached_writer else before.replace("level6-write-tokens(", custom + "(")
    first = writer.index("  literals := ((position < match-position)?")
    end = writer.index("  length :=", first)
    writer = writer[:first] + writer[end:]
    old = "level6-accumulate(literals.bytes, literals.bitbuf, literals.bitcount, code, width)"
    assert writer.count(old) == 1
    writer = writer.replace(old, "level6-medium-prefix-match(bytes, bitbuf, bitcount, input, position, match-position, words, code, width)")
    extra = "    | 2u64 => level6-medium-prefix-two(bytes, bitbuf, bitcount, input, position, words, code, width)\n" if args.pair else ""
    helpers = HELPER.replace("@TWO@", extra) + (TWO if args.pair else "")
    if has_cached_writer:
        source = source.replace(before, helpers + writer)
    else:
        dispatch = definition(source, "level6-medium-write-compressed")
        selected = dispatch.replace("level6-write-tokens(", custom + "(")
        assert dispatch != selected
        source = source.replace(dispatch, helpers + writer + "\n\n" + selected)
    args.destination.write_text(source)


if __name__ == "__main__":
    main()
