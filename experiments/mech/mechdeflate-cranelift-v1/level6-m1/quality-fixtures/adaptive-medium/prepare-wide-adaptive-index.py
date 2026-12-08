"""Use the adaptive parser with a distance row and block-relative tokens."""

from argparse import ArgumentParser
from pathlib import Path


DISTANCES = """// The prefilled row stores gaps. A candidate's ordinal is one-based
// and monotonically decreases while walking predecessors.
level6-medium-current(history<[u16]:1,_>, position<u64>) => (out<u64>) :=
  out := bt-word16(history[bits/wrapping-add(position, 1u64)]).

level6-medium-first-ordinal(history<[u16]:1,_>, position<u64>) => (out<u64>) :=
  distance := level6-medium-current(history, position)
  out := (distance < 32768u64?
    | true => bits/wrapping-sub(bits/wrapping-add(position, 1u64), distance)
    | false => 0u64).

level6-medium-older-ordinal(history<[u16]:1,_>, node<u64>) => (out<u64>) :=
  difference := bt-word16(history[node])
  older := bits/wrapping-sub(node, difference)
  out := (older < node? | true => older | false => 0u64).

// Only the low 16 bits of a successful ordinal travel in a search
// result. Reconstruction uses the admitted 32,767-byte distance.
level6-medium-expand-ordinal(position<u64>, found<u64>) => (out<u64>) :=
  edge := bits/wrapping-add(position, 1u64)
  distance := bits/and(bits/wrapping-sub(edge, bits/and(found, 65535u64)), 65535u64)
  out := bits/wrapping-sub(edge, distance).

"""


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def widen_tallies(section):
    section = section.replace("[u16]:1,512", "[u32]:1,512")
    start = section.index("level6-medium-empty-counts(")
    end = section.index("// The query and its predecessor", start)
    counts = (section[start:end].replace("0u16", "0u32").replace("bt-word16", "bt-word32")
              .replace("bt-narrow16", "bt-narrow32"))
    section = section[:start] + counts + section[end:]
    start = section.index("level6-medium-load-tallies(")
    end = section.index("level6-medium-make-tallied-code(", start)
    section = section[:start] + section[end:]
    section = once(section, "level6-medium-pack-tallies(heads, base, n, 0u64, empty, 0u64)",
                   "huff-pack-active-symbols(heads, base, n, 0u64, empty, 0u64)")
    section = once(section, "out := bt-word16(counts[bits/wrapping-add(1u64, bits/and(symbol, 511u64))])",
                   "out := bt-word32(counts[bits/wrapping-add(1u64, bits/and(symbol, 511u64))])")
    return once(section, "next[slot] = (slot == 257u64? | true => 1u16 | false => 0u16)",
                "next[slot] = (slot == 257u64? | true => 1u32 | false => 0u32)")


def replace_index(section):
    section = section.replace("[u16]:1,131393", "[u16]:1,_")
    section = section.replace("  history-span! := sequence/length(history) >= 131393u64\n", "")
    start = section.index("level6-medium-hash(")
    hash_end = section.index("// Keep the newest ordinal", start)
    stop = section.index("level6-medium-empty-counts(", start)
    section = section[:hash_end] + DISTANCES + section[stop:]
    start = section.index("level6-medium-empty-history(")
    stop = section.index("// The two 32-bit price lanes", start)
    section = section[:start] + section[stop:]
    section = section.replace("bt-word16(history[bits/wrapping-add(321u64, bits/and(node, 65535u64))])",
                              "level6-medium-older-ordinal(history, node)")
    section = once(section, "bt-word16(history[bits/wrapping-add(321u64, bits/and(ordinal, 65535u64))])",
                   "level6-medium-older-ordinal(history, ordinal)")
    section = section.replace("bt-word16(history[bits/wrapping-add(322u64, bits/and(position, 65535u64))])",
                              "level6-medium-first-ordinal(history, position)")
    section = once(section, """  ordinal := (tail != 0u64? | true => bt-word16(history[bits/wrapping-add(322u64, bits/and(offset, 65535u64))]) | false => bits/wrapping-add(position, 1u64))
  out := (ordinal > bits/wrapping-add(cutoff, tail)?""",
                   """  gap := (tail != 0u64? | true => level6-medium-current(history, offset) | false => 0u64)
  out := (gap < 32768u64?""")
    section = once(section, "bits/shift-left-wrap(attempts, 16u64), node)).",
                   "bits/shift-left-wrap(attempts, 16u64), bits/and(node, 65535u64))).")
    section = once(section, "level6-reference-found(node, attempts)", "level6-reference-found(bits/and(node, 65535u64), attempts)")
    assert section.count("  ordinal := bits/and(found, 65535u64)") == 2
    section = section.replace("  ordinal := bits/and(found, 65535u64)", "  ordinal := level6-medium-expand-ordinal(position, found)")
    section = once(section, """  initial := level6-medium-empty-history()
  started := level6-medium-forward-key(initial, 0u64, 0u64)
  indexed := level6-medium-forward-index(started, input, 1u64, length - 3u64)""",
                   """  stop := length - 3u64
  ~empty := [0u16 | i <- 0u64..=stop, i < stop]
  empty[1u64] = 32768u16
  indexed := level6-indexed-build(level6-indexed-seeded-heads(), empty, input, 1u64, stop)
  indexed-span! := sequence/length(indexed) == stop""")
    return section


def widen_blocks(section):
    section = once(section, "position<u64>, length<u64>, distance<u64>) => (out<level6-medium-tallied>)",
                   "position<u64>, begin<u64>, length<u64>, distance<u64>) => (out<level6-medium-tallied>)")
    section = once(section, "level6-medium-record-match(counts<",
                   """// Eight length bits, fifteen distance bits, and nineteen position
// bits leave exactly twenty-two bits for the cached recipe and slot.
level6-medium-record-match(counts<""")
    section = once(section, """  token := level6-period-token(position, length, distance)
  cached-length := bits/shift-left-wrap(recipe, 41u64)
  cached-slot := bits/shift-left-wrap(slot, 58u64)""",
                   """  relative := bits/wrapping-sub(position, begin)
  lead := bits/or(bits/wrapping-sub(length, 3u64), bits/shift-left-wrap(distance, 8u64))
  token := bits/or(lead, bits/shift-left-wrap(relative, 23u64))
  cached-length := bits/shift-left-wrap(recipe, 42u64)
  cached-slot := bits/shift-left-wrap(slot, 59u64)""")
    section = once(section, """  match-position := (more? | true => bits/and(bits/shift-right-wrap(token, 25u64), 65535u64) | false => end)
  length := bits/and(token, 511u64)
  distance := bits/and(bits/shift-right-wrap(token, 9u64), 65535u64)""",
                   """  relative := bits/and(bits/shift-right-wrap(token, 23u64), 524287u64)
  match-position := (more? | true => bits/wrapping-add(begin, relative) | false => end)
  length := bits/wrapping-add(3u64, bits/and(token, 255u64))
  distance := bits/and(bits/shift-right-wrap(token, 8u64), 32767u64)""")
    section = once(section, "bits/shift-right-wrap(token, 41u64)", "bits/shift-right-wrap(token, 42u64)")
    section = once(section, "bits/shift-right-wrap(token, 58u64)", "bits/shift-right-wrap(token, 59u64)")
    section = once(section, "  stored := 35u64 + bits/and(bits/wrapping-sub(0u64, bitcount + 3u64), 7u64) + 8u64 * (end - begin)",
                   """  length := end - begin
  chunks := (length + 65534u64) / 65535u64
  stored := 35u64 + bits/and(bits/wrapping-sub(0u64, bitcount + 3u64), 7u64) + 40u64 * (chunks - 1u64) + 8u64 * length""")
    section = once(section, "position<u64>, begin<u64>, end<u64>, minimum<u64>, recalc-at<u64>) => (out<level6-medium-block-result>)",
                   "position<u64>, begin<u64>, bound<u64>, end<u64>, minimum<u64>, recalc-at<u64>) => (out<level6-medium-block-result>)")
    section = once(section, "level6-reference-literal-limit(position, begin, end, end,",
                   "level6-reference-literal-limit(position, begin, bound, end,")
    section = once(section, "picked.position, length, distance)", "picked.position, begin, length, distance)")
    section = once(section, "  remaining := stop < end", "  remaining := stop < bound && sequence/length(recorded.tokens) < 50000u64")
    section = once(section, "old-next, stop, begin, end, floor, recalc-next", "old-next, stop, begin, bound, end, floor, recalc-next")
    section = once(section, "  minimum := level6-initial-minimum(input, begin, end - begin)",
                   """  bound := optimal-maximum-block-end(begin, end)
  minimum := level6-initial-minimum(input, begin, bound - begin)""")
    section = once(section, "0u64, 0u64, begin, begin, end, minimum, recalc", "0u64, 0u64, begin, begin, bound, end, minimum, recalc")
    return once(section, "sequence/with-capacity(0u64, length / 4u64)",
                "sequence/with-capacity(0u64, bt-minimum(length / 3u64, 50000u64))")


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("origin", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    source = args.origin.read_text()
    start = source.index("// An input of at most 65,535 bytes")
    builder = source.index("// A distance occupies one halfword.", start)
    old_parser = source.index("level6-indexed-current(", builder)
    dispatch = source.index("level6-reference-compress-mixed(", old_parser)
    section = source[start:builder]
    section = section[section.index("<level6-medium-seek-result>"):]
    section = widen_blocks(replace_index(widen_tallies(section)))
    tail = once(source[dispatch:], """      | false => (length <= 65535u64?
        | true => level6-compress-medium(input, output, length)
        | false => (length <= 1048576u64?
        | true => level6-indexed-compress(input, output)
        | false => level6-reference-compress(input, output))))).""",
                """      | false => (length <= 1048576u64?
        | true => level6-compress-medium(input, output, length)
        | false => level6-reference-compress(input, output)))).""")
    args.destination.write_text(source[:start] + source[builder:old_parser] + section + tail)


if __name__ == "__main__":
    main()
