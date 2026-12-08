"""Build the medium parser's predecessor links before the forward parse."""

from argparse import ArgumentParser
from pathlib import Path


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


REVERSE = """// The backward scan leaves the first ordinal at each bucket. At any
// parse position a word has been indexed before it exactly when that
// ordinal lies within the already processed prefix.
level6-medium-reverse-insert(history<[u16]:1,75856>, position<u64>, bucket<u64>) => (out<[u16]:1,75856>) :=
  successor := bt-word16(history[bucket])
  ~indexed := history
  indexed[bucket] = bt-narrow16(bits/wrapping-add(position, 1u64))
  out := (successor != 0u64?
    | true => level6-medium-reverse-link(indexed, position, successor)
    | false => indexed).

level6-medium-reverse-link(history<[u16]:1,75856>, position<u64>, successor<u64>) => (out<[u16]:1,75856>) :=
  ~indexed := history
  indexed[bits/wrapping-add(65536u64, successor)] = bt-narrow16(bits/wrapping-add(position, 1u64))
  out := indexed.

level6-medium-reverse-key(history<[u16]:1,75856>, position<u64>, key<u32>) => (out<[u16]:1,75856>) :=
  bucket := bits/wrapping-add(lz-hash(key, 16u64), 1u64)
  out := level6-medium-reverse-insert(history, position, bucket).

level6-medium-reverse-four(history<[u16]:1,75856>, position<u64>, word<u64>) => (out<[u16]:1,75856>) :=
  fourth := level6-medium-reverse-key(history, bits/wrapping-add(position, 3u64), bt-narrow32(bits/shift-right-wrap(word, 24u64)))
  third := level6-medium-reverse-key(fourth, bits/wrapping-add(position, 2u64), bt-narrow32(bits/shift-right-wrap(word, 16u64)))
  second := level6-medium-reverse-key(third, bits/wrapping-add(position, 1u64), bt-narrow32(bits/shift-right-wrap(word, 8u64)))
  out := level6-medium-reverse-key(second, position, bt-narrow32(word)).

level6-medium-reverse-index(history<[u16]:1,75856>, input<[u8]>, stop<u64>) => (out<[u16]:1,75856>) :=
  more := stop > 1u64
  four := stop >= 5u64
  next := (four? | true => bits/wrapping-sub(stop, 4u64) | false => bits/wrapping-sub(stop, 1u64))
  indexed := (four?
    | true => level6-medium-reverse-four(history, next, word-readable(input, next))
    | false => (more?
      | true => level6-medium-reverse-key(history, next, prefix-readable(input, next))
      | false => level6-medium-reverse-insert(history, 0u64, 1u64)))
  out := (more? | true => level6-medium-reverse-index(indexed, input, next) | false => indexed).

"""


def reverse_index(layout):
    if layout == "conditional":
        return REVERSE
    first = REVERSE.index("  out := (successor != 0u64?")
    last = REVERSE.index("level6-medium-reverse-key(", first)
    stem = REVERSE[:first].replace("level6-medium-reverse-insert(history<",
        "// Ordinal 10,000 is above every position in the bounded block.\nlevel6-medium-reverse-insert(history<", 1)
    return stem + """  slot := (successor != 0u64? | true => successor | false => 10000u64)
  indexed[bits/wrapping-add(65536u64, slot)] = bt-narrow16(bits/wrapping-add(position, 1u64))
  out := indexed.

""" + REVERSE[last:]


def batch_reverse_reads(source):
    begin = source.index("level6-medium-reverse-four(history<")
    end = source.index("level6-medium-reverse-index(history<", begin)
    sequential = source[begin:end].replace("level6-medium-reverse-four(", "level6-medium-reverse-sequential(", 1)
    batch = """// Adjacent distinct buckets can all be read before any index update.
// A repeated bucket uses the insertion order of single-key operations.
level6-medium-reverse-distinct(history<[u16]:1,75856>, position<u64>, a<u64>, b<u64>, c<u64>, d<u64>) => (out<[u16]:1,75856>) :=
  first := bt-word16(history[a])
  second := bt-word16(history[b])
  third := bt-word16(history[c])
  fourth := bt-word16(history[d])
  a-slot := (first != 0u64? | true => first | false => 10000u64)
  b-slot := (second != 0u64? | true => second | false => 10000u64)
  c-slot := (third != 0u64? | true => third | false => 10000u64)
  d-slot := (fourth != 0u64? | true => fourth | false => 10000u64)
  p0 := bt-narrow16(bits/wrapping-add(position, 1u64))
  p1 := bt-narrow16(bits/wrapping-add(position, 2u64))
  p2 := bt-narrow16(bits/wrapping-add(position, 3u64))
  p3 := bt-narrow16(bits/wrapping-add(position, 4u64))
  ~indexed := history
  indexed[a] = p0
  indexed[b] = p1
  indexed[c] = p2
  indexed[d] = p3
  indexed[bits/wrapping-add(65536u64, a-slot)] = p0
  indexed[bits/wrapping-add(65536u64, b-slot)] = p1
  indexed[bits/wrapping-add(65536u64, c-slot)] = p2
  indexed[bits/wrapping-add(65536u64, d-slot)] = p3
  out := indexed.

level6-medium-reverse-four(history<[u16]:1,75856>, position<u64>, word<u64>) => (out<[u16]:1,75856>) :=
  a := bits/wrapping-add(lz-hash(bt-narrow32(word), 16u64), 1u64)
  b := bits/wrapping-add(lz-hash(bt-narrow32(bits/shift-right-wrap(word, 8u64)), 16u64), 1u64)
  c := bits/wrapping-add(lz-hash(bt-narrow32(bits/shift-right-wrap(word, 16u64)), 16u64), 1u64)
  d := bits/wrapping-add(lz-hash(bt-narrow32(bits/shift-right-wrap(word, 24u64)), 16u64), 1u64)
  distinct := a != b && a != c && a != d && b != c && b != d && c != d
  out := (distinct?
    | true => level6-medium-reverse-distinct(history, position, a, b, c, d)
    | false => level6-medium-reverse-sequential(history, position, word)).

"""
    return source[:begin] + sequential + batch + source[end:]


def reshape(source, layout, separate, projection):
    source = once(source, "<level6-medium-probe> := <{history<[u16]:1,75856> word<u64>}>\n", "")
    begin = source.index("// Heads use the original 16-bit hash.")
    end = source.index("level6-medium-increment(history<", begin)
    source = source[:begin] + reverse_index(layout) + source[end:]
    source = once(source, "// occurrence bounds every such candidate, including hash collisions.",
                  "// occurrence proves whether any candidate ending has been indexed.")
    source = once(source, "// before this probe and has already been indexed. The latest indexed",
                  "// before this probe and has already been indexed. The earliest bucket")
    source = once(source, """  older := bt-saturating-sub(projected, tail)
  cutoff := (older == 0u64? | true => near | false => 0u64)""", """  absent := projected == 0u64 || projected > position
  cutoff := (absent? | true => near | false => 0u64)""")

    source = once(source, """  bucket := bits/wrapping-add(level6-reference-bucket(bt-narrow32(query), position), 1u64)
  head := history[bucket]
  node := bt-word16(head)""", """  node := bt-word16(history[bits/wrapping-add(65537u64, position)])""")
    source = once(source, "(out<level6-medium-probe>) :=\n  query :=", "(out<u64>) :=\n  query :=")
    source = once(source, "  out := {history: level6-medium-insert(history, bucket, position, head), word: match}.",
                  "  out := match.")
    source = once(source, """    | false => {history: level6-medium-tally-tail(history, input, position, end), word: 0u64})
  missed := more && bits/and(probe.word, 65535u64) == 0u64
  out := (missed?
    | true => level6-medium-seek(level6-medium-increment(probe.history, byte-readable(input, position)), input, position + 1u64, end, minimum)
    | false => {history: probe.history, position: position, word: probe.word}).""", """    | false => 0u64)
  missed := more && bits/and(probe, 65535u64) == 0u64
  out := (missed?
    | true => level6-medium-seek(level6-medium-increment(history, byte-readable(input, position)), input, position + 1u64, end, minimum)
    | false => {history: (more? | true => history | false => level6-medium-tally-tail(history, input, position, end)), position: position, word: probe}).""")
    source = once(source, """    | false => {history: history, word: 0u64})
  next-length := bits/shift-right-wrap(probe.word, 16u64)
  next-distance := bits/and(probe.word, 65535u64)""", """    | false => 0u64)
  next-length := bits/shift-right-wrap(probe, 16u64)
  next-distance := bits/and(probe, 65535u64)""")
    source = once(source, "level6-medium-lazy(level6-medium-increment(probe.history, byte-readable(input, position)), input, position + 1u64, end, probe.word)",
                  "level6-medium-lazy(level6-medium-increment(history, byte-readable(input, position)), input, position + 1u64, end, probe)")
    source = once(source, "| false => {history: probe.history, position: position, word: word})",
                  "| false => {history: history, position: position, word: word})")
    source = once(source, """  looked := length < bt-minimum(end - picked.position, 65u64)
  start := picked.position + (looked? | true => 2u64 | false => 1u64)
  indexed := ((more && end - stop >= 5u64)?
    | true => level6-medium-refill(picked.history, input, start, stop)
    | false => picked.history)
""", "")
    source = once(source, "level6-medium-tally-match(indexed, length, distance)",
                  "level6-medium-tally-match(picked.history, length, distance)")
    source = once(source, "| false => {history: indexed, tokens: next}",
                  "| false => {history: picked.history, tokens: next}")
    source = once(source, """  initial := level6-medium-empty-history()
  history := level6-medium-increment(initial, 256u64)""", """  initial := level6-medium-empty-history()
  indexed := level6-medium-reverse-index(initial, input, length - 4u64)
  history := level6-medium-increment(indexed, 256u64)""")
    if separate:
        source = separate_counts(source)
    if projection != "first":
        source = ending_link(source, projection)
    return source


SKIP_RECENT = """// The ending-word predecessor bounds every improving start. Count
// rejected earlier-chain entries against the same attempt budget.
level6-medium-before-ending(history<[u16]:1,75856>, node<u64>, limit<u64>, attempts<u64>) => (out<u64>) :=
  discard := node > limit && attempts > 1u64
  next := (discard? | true => bt-word16(history[bits/wrapping-add(65536u64, node)]) | false => 0u64)
  out := (discard?
    | true => level6-medium-before-ending(history, next, limit, bits/wrapping-sub(attempts, 1u64))
    | false => ((node <= limit)? | true => level6-reference-found(node, attempts) | false => 0u64)).

"""


def ending_link(source, projection):
    source = once(source, "  indexed := level6-medium-reverse-index(initial, input, length - 4u64)",
                  """  final-key := length - 4u64
  started := level6-medium-reverse-key(initial, final-key, prefix-readable(input, final-key))
  indexed := level6-medium-reverse-index(started, input, final-key)""")
    begin = source.index("// If a match improves the floor")
    end = source.index("level6-medium-eligible-prefix(history<", begin)
    source = source[:begin] + (SKIP_RECENT if projection == "latest" else "") + source[end:]
    begin = source.index("  ending := (longer?", source.index("level6-medium-wide-candidate(history<"))
    end = source.index("level6-medium-wide-walk(history<", begin)
    trailer = """  offset := bits/wrapping-add(position, tail)
  ordinal := (tail != 0u64? | true => bt-word16(history[bits/wrapping-add(65537u64, offset)]) | false => bits/wrapping-add(position, 1u64))
  limit := bt-saturating-sub(ordinal, tail)
@CURSOR@  out := (@NODE@ != 0u64?
    | true => (longer?
      | true => level6-medium-eligible-ending(history, input, query, tail, prefix-readable(input, offset), 0u64, @NODE@, @DEPTH@)
      | false => level6-medium-eligible-prefix(history, input, query, required, 0u64, @NODE@, @DEPTH@))
    | false => 0u64).

"""
    if projection == "latest":
        cursor = """  recent := (limit != 0u64? | true => level6-medium-before-ending(history, node, limit, attempts) | false => 0u64)
  selected := bits/and(recent, 65535u64)
  remaining := bits/shift-right-wrap(recent, 16u64)
"""
        trailer = trailer.replace("@CURSOR@", cursor).replace("@NODE@", "selected").replace("@DEPTH@", "remaining")
    else:
        cursor = "  selected := (limit != 0u64? | true => node | false => 0u64)\n"
        trailer = trailer.replace("@CURSOR@", cursor).replace("@NODE@", "selected").replace("@DEPTH@", "attempts")
    return source[:begin] + trailer + source[end:]


def separate_counts(source):
    begin = source.index("<level6-medium-seek-result> :=")
    end = source.index("// The backward scan", begin)
    source = source[:begin] + "<level6-medium-seek-result> := <{history<[u16]:1,320> position<u64> word<u64>}>\n\n" + source[end:]
    begin = source.index("level6-medium-increment(history<")
    end = source.index("// The query and its predecessor", begin)
    counts = source[begin:end].replace("75856", "320").replace("75537u64", "1u64")
    source = source[:begin] + counts + source[end:]
    begin = source.index("level6-medium-seek(history<")
    end = source.index("level6-medium-empty-history()", begin)
    parse = source[begin:end].replace("75856", "320")
    for function in ("seek", "lazy", "parse"):
        parse = once(parse, f"level6-medium-{function}(history<[u16]:1,320>, input",
                     f"level6-medium-{function}(history<[u16]:1,320>, index<[u16]:1,75856>, input")
    parse = parse.replace("level6-medium-probe-position(history, input", "level6-medium-probe-position(index, input")
    for call in (
        "level6-medium-seek(level6-medium-increment(history, byte-readable(input, position)), input",
        "level6-medium-lazy(level6-medium-increment(history, byte-readable(input, position)), input",
        "level6-medium-seek(history, input",
        "level6-medium-lazy(found.history, input",
        "level6-medium-parse(level6-medium-tally-match(picked.history, length, distance), input",
    ):
        parse = once(parse, call, call.removesuffix("input") + "index, input")
    source = source[:begin] + parse + source[end:]
    begin = source.index("level6-medium-load-tallies(heads<")
    end = source.index("level6-reference-compress-mixed(input<", begin)
    output = source[begin:end].replace("heads<[u16]:1,75856>", "heads<[u16]:1,320>").replace("75537u64", "1u64")
    output = once(output, "level6-compress-medium(input<", """level6-medium-empty-tallies() => (out<[u16]:1,320>) :=
  out := [0u16 | cell <- 0u64..=319u64].

level6-compress-medium(input<""")
    output = once(output, "  history := level6-medium-increment(indexed, 256u64)",
                  "  zeros := level6-medium-empty-tallies()\n  history := level6-medium-increment(zeros, 256u64)")
    output = once(output, "level6-medium-parse(history, input", "level6-medium-parse(history, indexed, input")
    return source[:begin] + output + source[end:]


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("origin", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--layout", choices=("conditional", "sink"), default="conditional")
    parser.add_argument("--separate-tally", action="store_true")
    parser.add_argument("--projection", choices=("first", "none-after", "latest"), default="first")
    parser.add_argument("--batch-reverse-reads", action="store_true")
    args = parser.parse_args()
    source = reshape(args.origin.read_text(), args.layout, args.separate_tally, args.projection)
    if args.batch_reverse_reads:
        source = batch_reverse_reads(source)
    args.destination.write_text(source)


if __name__ == "__main__":
    main()
