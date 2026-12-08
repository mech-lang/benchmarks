"""Reuse the match fields that the medium parser already computes."""

from argparse import ArgumentParser
from pathlib import Path
import re


FIELDS = """  token := level6-period-token(position, length, distance)
  cached-length := bits/shift-left-wrap(recipe, 39u64)
  cached-slot := bits/shift-left-wrap(slot, 57u64)
  packed := bits/or(token, bits/or(cached-length, cached-slot))
"""

PAYLOAD = """  distance-width := bt-saturating-sub(bits/shift-right-wrap(slot, 1u64), 1u64)
  distance-mask := bits/wrapping-sub(bits/shift-left-wrap(1u64, distance-width), 1u64)
  distance-value := bits/and(bits/wrapping-sub(distance, 1u64), distance-mask)
  lead := bits/or(bits/wrapping-sub(length, 3u64), bits/shift-left-wrap(position, 8u64))
  middle := bits/or(bits/shift-left-wrap(recipe, 22u64), bits/shift-left-wrap(slot, 39u64))
  tail := bits/or(bits/shift-left-wrap(distance-value, 44u64), bits/shift-left-wrap(distance-width, 56u64))
  packed := bits/or(lead, bits/or(middle, tail))
"""

WRITE_PAYLOAD = """// The parser has already selected the DEFLATE symbols and their extra bits.
level6-medium-cached-bits(token<u64>, words<[u32]>) => (out<(u64,u64)>) :=
  recipe := bits/and(bits/shift-right-wrap(token, 22u64), 131071u64)
  length-symbol := bits/and(recipe, 511u64)
  length-extra := bits/shift-right-wrap(recipe, 12u64)
  length-width := bits/and(bits/shift-right-wrap(recipe, 9u64), 7u64)
  slot := bits/and(bits/shift-right-wrap(token, 39u64), 31u64)
  distance-extra := bits/and(bits/shift-right-wrap(token, 44u64), 4095u64)
  distance-width := bits/shift-right-wrap(token, 56u64)
  (length-code, length-code-width) := level6-symbol-bits(length-symbol, words)
  (distance-code, distance-code-width) := level6-symbol-bits(bits/wrapping-add(288u64, slot), words)
  first := bits/or(length-code, bits/shift-left-wrap(length-extra, length-code-width))
  second := bits/or(distance-code, bits/shift-left-wrap(distance-extra, distance-code-width))
  shift := bits/wrapping-add(length-width, length-code-width)
  width := bits/wrapping-add(shift, bits/wrapping-add(distance-width, distance-code-width))
  out := (bits/or(first, bits/shift-left-wrap(second, shift)), width).

"""


def replace(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def definition(text, name):
    return re.search(rf"^{name}\([^\n]+\n.+?(?=\n\n)", text, re.M | re.S)[0]


def reshape(source, mode):
    arithmetic = "level6-offset-slot(distance)"
    table = "optimal-offset-slot(distance, deflate-table-offset-slots)"
    tally = definition(source, "level6-medium-tally-match")
    if mode == "arithmetic":
        return replace(source, tally, replace(tally, table, arithmetic))

    # Medium input positions and distances fit in fourteen bits.
    # Match lengths 3 through 258 fit in eight bits after subtracting three.
    record = """level6-medium-record-match(history<[u16]:1,75856>, tokens<[u64]>, position<u64>, length<u64>, distance<u64>) => (out<level6-medium-tallied>) :=
  recipe := bt-word32(huff-get32(deflate-packed-writer-recipes, length))
  symbol := bits/and(recipe, 511u64)
  slot := @OFFSET@
  first := level6-medium-increment(history, symbol)
  tallied := level6-medium-increment(first, bits/wrapping-add(288u64, slot))
@PACK@  out := {history: tallied, tokens: sequence/append(tokens, packed)}."""
    record = record.replace("@OFFSET@", table if mode == "fields" else arithmetic)
    record = record.replace("@PACK@", FIELDS if mode == "fields" else PAYLOAD)
    source = replace(source, tally + "\n\n", "")
    marker = "level6-medium-parse(history<"
    source = replace(source, marker, record + "\n\n" + marker)
    source = replace(source, """  next := (more?
    | true => sequence/append(tokens, level6-period-token(picked.position, length, distance))
    | false => tokens)
  out := (more?
    | true => level6-medium-parse(level6-medium-tally-match(picked.history, length, distance), input, next, stop, end, minimum)
    | false => {history: picked.history, tokens: next}).""",
        """  recorded := (more?
    | true => level6-medium-record-match(picked.history, tokens, picked.position, length, distance)
    | false => {history: picked.history, tokens: tokens})
  out := (more?
    | true => level6-medium-parse(recorded.history, input, recorded.tokens, stop, end, minimum)
    | false => recorded).""")
    writer = definition(source, "level6-write-tokens").replace("level6-write-tokens(", "level6-medium-write-tokens(")
    code = "level6-match-bits(distance, words, bt-word32(huff-get32(deflate-packed-writer-recipes, length)), level6-offset-slot(distance))"
    if mode == "fields":
        writer = writer.replace("bits/shift-right-wrap(token, 25u64)", "bits/and(bits/shift-right-wrap(token, 25u64), 16383u64)")
        writer = replace(writer, code, "level6-match-bits(distance, words, bits/and(bits/shift-right-wrap(token, 39u64), 131071u64), bits/shift-right-wrap(token, 57u64))")
    else:
        writer = writer.replace("bits/shift-right-wrap(token, 25u64)", "bits/and(bits/shift-right-wrap(token, 8u64), 16383u64)")
        writer = replace(writer, """  length := bits/and(token, 511u64)
  distance := bits/and(bits/shift-right-wrap(token, 9u64), 65535u64)""",
            "  length := bits/wrapping-add(3u64, bits/and(token, 255u64))")
        writer = WRITE_PAYLOAD + replace(writer, code, "level6-medium-cached-bits(token, words)")
    marker = "level6-medium-write-compressed(bytes<"
    source = replace(source, marker, writer + "\n\n" + marker)
    dispatch = definition(source, "level6-medium-write-compressed")
    output = """  out := level6-medium-write-tokens(header.bytes, header.bitbuf, header.bitcount, input, 0u64, end, 0u64, tokens, words, 0u64, count)."""
    return replace(source, dispatch, dispatch.split("  out :=", 1)[0] + output)


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("mode", choices=("arithmetic", "fields", "payload"))
    args = cli.parse_args()
    args.destination.write_text(reshape(args.origin.read_text(), args.mode))


if __name__ == "__main__":
    main()
