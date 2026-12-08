"""Give the bounded match search a byte span with readable padding."""

from argparse import ArgumentParser
from pathlib import Path
import re


READS = """// The medium route admits fewer than 10,000 source bytes. Add zero
// padding so checked 8-byte reads at all possible positions fit.
level6-medium-padding := [0u8 | i <- 0u64..=16390u64]

level6-medium-padded-byte(input<[u8]>, at<u64>) => (out<u64>) :=
  slot := bits/wrapping-add(bits/and(at, 16383u64), 1u64)
  out<u64> := input[slot].

level6-medium-padded-prefix(input<[u8]>, at<u64>) => (out<u32>) :=
  start := bits/and(at, 16383u64)
  a<u64> := input[bits/wrapping-add(start, 1u64)]
  b<u64> := input[bits/wrapping-add(start, 2u64)]
  c<u64> := input[bits/wrapping-add(start, 3u64)]
  d<u64> := input[bits/wrapping-add(start, 4u64)]
  low := bits/or(a, bits/shift-left-wrap(b, 8u64))
  high := bits/or(c, bits/shift-left-wrap(d, 8u64))
  out := bt-narrow32(bits/or(low, bits/shift-left-wrap(high, 16u64))).

level6-medium-padded-word(input<[u8]>, at<u64>) => (out<u64>) :=
  start := bits/and(at, 16383u64)
  a<u64> := input[bits/wrapping-add(start, 1u64)]
  b<u64> := input[bits/wrapping-add(start, 2u64)]
  c<u64> := input[bits/wrapping-add(start, 3u64)]
  d<u64> := input[bits/wrapping-add(start, 4u64)]
  e<u64> := input[bits/wrapping-add(start, 5u64)]
  f<u64> := input[bits/wrapping-add(start, 6u64)]
  g<u64> := input[bits/wrapping-add(start, 7u64)]
  h<u64> := input[bits/wrapping-add(start, 8u64)]
  ab := bits/or(a, bits/shift-left-wrap(b, 8u64))
  cd := bits/or(c, bits/shift-left-wrap(d, 8u64))
  ef := bits/or(e, bits/shift-left-wrap(f, 8u64))
  gh := bits/or(g, bits/shift-left-wrap(h, 8u64))
  low := bits/or(ab, bits/shift-left-wrap(cd, 16u64))
  high := bits/or(ef, bits/shift-left-wrap(gh, 16u64))
  out := bits/or(low, bits/shift-left-wrap(high, 32u64)).

// The output can still include only bytes from the original input.
// Clamp the final compared word at the original match ceiling.
level6-medium-padded-extend(input<[u8]>, at<u64>, prior<u64>, length<u64>, maximum<u64>) => (out<u64>) :=
  input-span! := sequence/length(input) >= 16391u64
  left := level6-medium-padded-word(input, bits/wrapping-add(at, length))
  right := level6-medium-padded-word(input, bits/wrapping-add(prior, length))
  width := bits/shift-right-wrap(bits/trailing-zeros(bits/xor(left, right)), 3u64)
  next := bt-minimum(maximum, bits/wrapping-add(length, width))
  out := ((width == 8u64 && next < maximum)?
    | true => level6-medium-padded-extend(input, at, prior, next, maximum)
    | false => next).

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--index-only", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index("// One contiguous input below 10,000 bytes")
    finish_marker = "level6-medium-increment(history<" if args.index_only else "level6-medium-empty-history()"
    finish = source.index(finish_marker, start)
    tail = source.index("level6-compress-medium(input<", finish)
    stop = source.index("// A distance occupies one halfword.", tail)
    parser = source[start:finish]
    for helper, padded in (
        ("byte-readable", "padded-byte"), ("prefix-readable", "padded-prefix"),
        ("word-readable", "padded-word"), ("extend-length", "padded-extend"),
    ):
        parser = parser.replace(helper + "(input,", "level6-medium-" + padded + "(input,")
    parser = re.sub(r"^(  history-span!.*\n)",
                    r"\1  input-span! := sequence/length(input) >= 16391u64\n",
                    parser, flags=re.MULTILINE)
    entry = source[tail:stop]
    begin = "  initial := level6-medium-empty-history()"
    assert entry.count(begin) == 1
    entry = entry.replace(begin, """  reserved := sequence/with-capacity(0u8, 16391u64)
  copied := sequence/append-sublist(reserved, input, 0u64, length)
  padded := sequence/append-sublist(copied, level6-medium-padding, 0u64, 16391u64 - length)
""" + begin)
    call_sites = ["prefix-readable(input, final-key)", "level6-medium-reverse-index(started, input,"]
    if not args.index_only:
        call_sites.append("level6-medium-parse(history, input,")
    for marker in call_sites:
        assert entry.count(marker) == 1
        entry = entry.replace(marker, marker.replace("input,", "padded,"))
    entry = entry.replace("prefix-readable(padded, final-key)", "level6-medium-padded-prefix(padded, final-key)")
    helpers = READS.split("// The output can still include only bytes", 1)[0] if args.index_only else READS
    args.destination.write_text(source[:start] + helpers + parser + source[finish:tail] + entry + source[stop:])


if __name__ == "__main__":
    main()
