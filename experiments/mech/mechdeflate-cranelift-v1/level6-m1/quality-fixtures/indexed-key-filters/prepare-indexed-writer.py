"""Test joined literal and match writes with the same indexed parse."""

from argparse import ArgumentParser
from pathlib import Path


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def cache_distance_slot(source, writer):
    start = source.index("level6-indexed-accept(links<")
    stop = source.index("\n\n", start)
    record = source[start:stop]
    record = once(record, """  token := bits/or(bits/shift-left-wrap(at, 25u64), bits/or(bits/shift-left-wrap(distance, 9u64), length))
  counted := optimal-packed-tally-match(freqs, length, distance, deflate-table-length-slots, deflate-table-offset-slots)""",
                  """  slot := optimal-offset-slot(distance, deflate-table-offset-slots)
  fields := bits/or(bits/shift-left-wrap(at, 25u64), bits/or(bits/shift-left-wrap(distance, 9u64), length))
  token := bits/or(fields, bits/shift-left-wrap(slot, 57u64))
  length-slot<u64> := huff-get8(deflate-table-length-slots, length)
  litlen := optimal-tally-increment(freqs, bits/wrapping-add(257u64, length-slot))
  counted := optimal-tally-increment(litlen, bits/wrapping-add(288u64, slot))""")
    assert writer.count("bits/shift-right-wrap(token, 25u64)") == 2
    writer = writer.replace("bits/shift-right-wrap(token, 25u64)",
                            "bits/and(bits/shift-right-wrap(token, 25u64), 4294967295u64)")
    assert writer.count("level6-offset-slot(distance)") == 2
    writer = writer.replace("level6-offset-slot(distance)", "bits/shift-right-wrap(token, 57u64)")
    return source[:start] + record + source[stop:], writer


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--cache-distance-slot", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-write-tokens(bytes<")
    stop = source.index("// Level 6 lazy parsing", start)
    writer = source[start:stop]
    # Keep the shared table builders and match packers as they are.
    tables = writer.index("// The codebooks supply")
    coded = writer.index("level6-write-coded(header<", tables)
    writer = writer[:tables] + writer[coded:]
    for name in ("write-tokens", "write-coded", "write-coded-tokens", "write-compressed", "flush-adaptive"):
        writer = writer.replace(f"level6-{name}(", f"level6-indexed-{name}(")
    literals = """  literals := ((position < match-position)?
    | true => level6-write-literal-run(bytes, bitbuf, bitcount, input, position, match-position, words)
    | false => {bytes: bytes, bitbuf: bitbuf, bitcount: bitcount})
"""
    gather = "  step := level6-accumulate(literals.bytes, literals.bitbuf, literals.bitcount, code, width)"
    assert writer.count(literals) == writer.count(gather) == 2
    writer = writer.replace(literals, "").replace(
        gather, "  step := level6-medium-prefix-match(bytes, bitbuf, bitcount, input, position, match-position, words, code, width)")
    if args.cache_distance_slot:
        source, writer = cache_distance_slot(source, writer)
    source = once(source, "level6-indexed-blocks(input<", writer + "level6-indexed-blocks(input<")
    source = once(source, "level6-flush-adaptive(bytes, bitbuf, bitcount, block.input,",
                  "level6-indexed-flush-adaptive(bytes, bitbuf, bitcount, block.input,")
    args.destination.write_text(source)


if __name__ == "__main__":
    main()
