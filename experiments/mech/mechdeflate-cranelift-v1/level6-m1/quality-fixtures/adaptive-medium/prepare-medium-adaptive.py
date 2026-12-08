"""Keep the medium predecessor scan while adding reference block decisions."""

from argparse import ArgumentParser
from pathlib import Path


ADAPTIVE = """// Observations and the current match floor use the same cumulative
// counts as the reference parser. The count cells precede the index.
level6-medium-count(history<[u16]:1,75856>, symbol<u64>) => (out<u64>) :=
  out := bt-word16(history[bits/wrapping-add(1u64, bits/and(symbol, 511u64))]).

level6-medium-count-used(history<[u16]:1,75856>, cutoff<u64>, at<u64>, used<u64>) => (out<u64>) :=
  out := (at < 256u64?
    | true => (level6-medium-count(history, at) > cutoff?
      | true => level6-medium-count-used(history, cutoff, at + 1u64, used + 1u64)
      | false => level6-medium-count-used(history, cutoff, at + 1u64, used))
    | false => used).

level6-medium-recalculate(history<[u16]:1,75856>) => (out<u64>) :=
  total := bt-word32(level6-medium-class-total(history, 0u64, 256u64, 1u64, 0u64))
  cutoff := bits/shift-right-wrap(total, 10u64)
  out := level6-four-byte-minimum(optimal-choose-minimum(level6-medium-count-used(history, cutoff, 0u64, 0u64))).

<level6-medium-block-result> := <{history<[u16]:1,75856> tokens<[u64]> position<u64>}>

level6-medium-block(history<[u16]:1,75856>, input<[u8]>, tokens<[u64]>, old<[u32]>, observations<u64>, old-count<u64>, position<u64>, begin<u64>, end<u64>, minimum<u64>, recalc-at<u64>) => (out<level6-medium-block-result>) :=
  recalc := position >= recalc-at
  floor := (recalc? | true => level6-medium-recalculate(history) | false => minimum)
  recalc-next := (recalc? | true => recalc-at + bt-minimum(end - recalc-at, position - begin) | false => recalc-at)
  limit := level6-reference-literal-limit(position, begin, end, end, observations, old-count, recalc-next)
  found := level6-medium-seek(history, input, position, end, limit, floor - 1u64)
  more := bits/and(found.word, 65535u64) != 0u64
  picked := (more? | true => level6-medium-lazy(found.history, input, found.position, end, found.word) | false => found)
  length := bits/shift-right-wrap(picked.word, 16u64)
  distance := bits/and(picked.word, 65535u64)
  stop := bits/wrapping-add(picked.position, length)
  recorded := (more?
    | true => level6-medium-record-match(picked.history, tokens, picked.position, length, distance)
    | false => {history: picked.history, tokens: tokens})
  literals := bits/wrapping-sub(picked.position, position)
  seen := bits/wrapping-add(observations, bits/wrapping-add(literals, (more? | true => 1u64 | false => 0u64)))
  remaining := stop < end
  sample := remaining && (seen - old-count >= 512u64) && (stop - begin >= 5000u64) && (end - stop >= 5000u64)
  new := (sample? | true => level6-medium-observations(recorded.history) | false => old)
  split := (sample? | true => level6-reference-should-split(new, old, seen, old-count, stop - begin) | false => false)
  old-next := (sample? | true => seen | false => old-count)
  out := ((remaining && !split)?
    | true => level6-medium-block(recorded.history, input, recorded.tokens, new, seen, old-next, stop, begin, end, floor, recalc-next)
    | false => {history: recorded.history, tokens: recorded.tokens, position: stop}).

level6-medium-reset-counts(history<[u16]:1,75856>, slot<u64>) => (out<[u16]:1,75856>) :=
  ~next := history
  next[slot] = (slot == 257u64? | true => 1u16 | false => 0u16)
  out := (slot < 320u64? | true => level6-medium-reset-counts(next, slot + 1u64) | false => next).

level6-medium-blocks(history<[u16]:1,75856>, input<[u8]>, bytes<[u8]>, bitbuf<u64>, bitcount<u64>, tokens<[u64]>, begin<u64>, end<u64>) => (out<path-written>) :=
  minimum := level6-initial-minimum(input, begin, end - begin)
  recalc := begin + bt-minimum(end - begin, 10000u64)
  old := [0u32 | i <- 0u64..=9u64]
  block := level6-medium-block(history, input, tokens, old, 0u64, 0u64, begin, begin, end, minimum, recalc)
  last := block.position == end
  final := (last? | true => 1u64 | false => 0u64)
  written := level6-medium-price-flush(bytes, bitbuf, bitcount, input, begin, block.position, block.tokens, block.history, final)
  out := (last?
    | true => written
    | false => level6-medium-blocks(level6-medium-reset-counts(block.history, 1u64), input, written.bytes, written.bitbuf, written.bitcount, sequence/clear(block.tokens), block.position, end)).

level6-medium-only-block(history<[u16]:1,75856>, input<[u8]>, bytes<[u8]>, tokens<[u64]>, length<u64>) => (out<path-written>) :=
  minimum := level6-initial-minimum(input, 0u64, length)
  parsed := level6-medium-parse(history, input, tokens, 0u64, length, minimum - 1u64)
  out := level6-medium-price-flush(bytes, 0u64, 0u64, input, 0u64, length, parsed.tokens, parsed.history, 1u64).

"""


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def cover_sort_alphabet(source):
    start = source.index("<level6-small-sort-state>")
    end = source.index("level6-short-reverse-bits(", start)
    sorter = source[start:end]
    sorter = once(sorter, "// tail of the same buffer until the output keys are complete.",
                  """// tail of the same buffer until the output keys are complete.
// Every one of the 288 literal/length symbols can have frequency at
// least 64. Reserve a full alphabet of keys beginning at cell 641.""")
    sorter = once(sorter, "0u64..=671u64", "0u64..=927u64")
    return source[:start] + sorter.replace(":1,672", ":1,928") + source[end:]


def compact_sort_alphabet(source):
    start = source.index("<level6-small-sort-state>")
    end = source.index("level6-short-reverse-bits(", start)
    sorter = source[start:end]
    sorter = once(sorter, """// The first 288 words become the sorted keys and then the tree.
// Bucket heads, predecessor links, and large frequencies stay in the
// tail of the same buffer until the output keys are complete.""",
                  """// High-frequency keys grow toward the front of the 288-key region
// in ascending order. The low buckets fill from the front. Each
// symbol appears once, so the two ranges cannot overlap. Move high
// keys forward into any gap before using the same row for the tree.""")
    original = """  prior := (at > 0u64? | true => state[bits/wrapping-add(640u64, at)] | false => key)
  move := prior > key
  ~next := state
  next[bits/wrapping-add(641u64, at)] = (move? | true => prior | false => key)
  out := (move? | true => level6-small-sort-high(next, key, at - 1u64) | false => next)."""
    replacement = """  prior := (at < 288u64? | true => state[bits/wrapping-add(at, 1u64)] | false => key)
  move := prior < key
  ~next := state
  next[at] = (move? | true => prior | false => key)
  out := (move? | true => level6-small-sort-high(next, key, bits/wrapping-add(at, 1u64)) | false => next)."""
    sorter = once(sorter, original, replacement)
    sorter = once(sorter, "level6-small-sort-high(state, key, high)",
                  "level6-small-sort-high(state, key, bits/wrapping-sub(288u64, high))")
    sorter = once(sorter, "  more := at < high\n  out := (more?",
                  "  more := at < high && count + high < 288u64\n  out := (more?")
    sorter = once(sorter, "state[bits/wrapping-add(641u64, at)]",
                  "state[bits/wrapping-add(bits/wrapping-sub(289u64, high), at)]")
    sorter = once(sorter, "0u64..=671u64", "0u64..=639u64")
    return source[:start] + sorter.replace(":1,672", ":1,640") + source[end:]


def lookup_classes(source):
    start = source.index("level6-reference-class-total(freqs<")
    end = source.index("level6-reference-should-split(total<", start)
    body = source[start:end].replace("level6-reference-", "level6-medium-")
    body = body.replace("freqs<[u32]>", "history<[u16]:1,75856>")
    body = once(body, "bt-word32(huff-get32(freqs, position))", "level6-medium-count(history, position)")
    return body.replace("(freqs,", "(history,")


def medium_geometry(section):
    return (section.replace(":1,75856", ":1,98625").replace("75856u64", "98625u64")
            .replace("75855u64", "98624u64").replace("10321u64", "33090u64").replace("16383u64", "32767u64"))


def skip_small_events(section):
    section = once(section, "  recalc := position >= recalc-at", "  adaptive := end >= 10000u64\n  recalc := adaptive && position >= recalc-at")
    section = once(section, "  limit := level6-reference-literal-limit(position, begin, end, end, observations, old-count, recalc-next)",
                   """  limit := (adaptive?
    | true => level6-reference-literal-limit(position, begin, end, end, observations, old-count, recalc-next)
    | false => end)""")
    section = once(section, """  literals := bits/wrapping-sub(picked.position, position)
  seen := bits/wrapping-add(observations, bits/wrapping-add(literals, (more? | true => 1u64 | false => 0u64)))
  remaining := stop < end
  sample := remaining && (seen - old-count >= 512u64) && (stop - begin >= 5000u64) && (end - stop >= 5000u64)""",
                   """  remaining := stop < end
  seen := (adaptive && remaining?
    | true => bits/wrapping-add(observations, bits/wrapping-add(bits/wrapping-sub(picked.position, position), (more? | true => 1u64 | false => 0u64)))
    | false => observations)
  sample := (adaptive && remaining?
    | true => (seen - old-count >= 512u64) && (stop - begin >= 5000u64) && (end - stop >= 5000u64)
    | false => false)""")
    return section


def sized_history(section):
    section = section.replace(":1,98625", ":1,_").replace("98625u64", "75856u64")
    section = once(section, "level6-medium-forward-head(word<u64>) => (out<u64>) :=\n  out := bits/wrapping-add(33090u64, bits/and(level6-medium-hash(word), 65535u64)).",
                   """// The heads occupy the last 65,536 cells at either row size.
level6-medium-forward-head(word<u64>, capacity<u64>) => (out<u64>) :=
  out := bits/wrapping-sub(capacity, level6-medium-hash(word)).""")
    section = once(section, "head := level6-medium-forward-head(key)",
                   "head := level6-medium-forward-head(key, sequence/length(history))")
    section = once(section, "  a := level6-medium-forward-head(word)\n  b := level6-medium-forward-head(bits/shift-right-wrap(word, 8u64))\n"
                   "  c := level6-medium-forward-head(bits/shift-right-wrap(word, 16u64))\n  d := level6-medium-forward-head(bits/shift-right-wrap(word, 24u64))",
                   """  capacity := sequence/length(history)
  a := level6-medium-forward-head(word, capacity)
  b := level6-medium-forward-head(bits/shift-right-wrap(word, 8u64), capacity)
  c := level6-medium-forward-head(bits/shift-right-wrap(word, 16u64), capacity)
  d := level6-medium-forward-head(bits/shift-right-wrap(word, 24u64), capacity)""")
    section = once(section, "level6-medium-empty-history() => (out<[u16]:1,_>) :=\n  out := [0u16 | i <- 0u64..=98624u64].",
                   """level6-medium-empty-history(capacity<u64>) => (out<[u16]:1,_>) :=
  out := [0u16 | i <- 0u64..=capacity, i < capacity].""")
    return once(section, "  initial := level6-medium-empty-history()",
                """  capacity := (length < 10000u64? | true => 75856u64 | false => 98625u64)
  initial := level6-medium-empty-history(capacity)""")


def hoist_seek_limit(section):
    section = once(section, "end<u64>, limit<u64>, floor<u64>) => (out<level6-medium-seek-result>)",
                   "end<u64>, limit<u64>, last<u64>, floor<u64>) => (out<level6-medium-seek-result>)")
    section = once(section, "  last := bt-minimum(limit, bits/wrapping-sub(end, 4u64))\n", "")
    section = once(section, "bits/wrapping-add(position, 1u64), end, limit, floor)",
                   "bits/wrapping-add(position, 1u64), end, limit, last, floor)")
    return once(section, "  found := level6-medium-seek(history, input, position, end, limit, floor - 1u64)",
                """  last := bt-minimum(limit, bits/wrapping-sub(end, 4u64))
  found := level6-medium-seek(history, input, position, end, limit, last, floor - 1u64)""")


def separate_counts(section):
    section = once(section, "<level6-medium-seek-result> := <{history<[u16]:1,98625>",
                   "<level6-medium-seek-result> := <{counts<[u16]:1,512>")
    start = section.index("level6-medium-increment(")
    end = section.index("// The query and its predecessor", start)
    tally = section[start:end].replace("history", "counts").replace(":1,98625", ":1,512").replace("98625u64", "512u64")
    section = section[:start] + """level6-medium-empty-counts() => (out<[u16]:1,512>) :=
  out := [0u16 | i <- 0u64..=511u64].

""" + tally + section[end:]
    start = section.index("level6-medium-seek(history<")
    end = section.index("level6-medium-empty-history()", start)
    scanner = section[start:end]
    scanner = scanner.replace("history<[u16]:1,98625>, input<[u8]>", "history<[u16]:1,98625>, counts<[u16]:1,512>, input<[u8]>")
    scanner = scanner.replace("level6-medium-seek(level6-medium-increment(history,", "level6-medium-seek(history, level6-medium-increment(counts,")
    scanner = scanner.replace("level6-medium-lazy(level6-medium-increment(history,", "level6-medium-lazy(history, level6-medium-increment(counts,")
    scanner = scanner.replace("history: level6-medium-tally-tail(history,", "counts: level6-medium-tally-tail(counts,")
    scanner = scanner.replace("{history: history,", "{counts: counts,")
    record = scanner.index("<level6-medium-tallied>")
    scanner = scanner[:record] + scanner[record:].replace("history", "counts").replace(":1,98625", ":1,512")
    section = section[:start] + scanner + section[end:]
    start = section.index("level6-medium-load-tallies(")
    end = section.index("// Within a medium block", start)
    section = section[:start] + section[start:end].replace(":1,98625", ":1,512") + section[end:]
    section = section.replace("tokens<[u64]>, heads<[u16]:1,98625>", "tokens<[u64]>, heads<[u16]:1,512>")
    start = section.index("level6-medium-class-total(")
    end = section.index("level6-compress-medium(input<", start)
    block = section[start:end].replace("history", "counts").replace(":1,98625", ":1,512")
    block = once(block, "// counts as the reference parser. The count cells precede the index.",
                 "// counts as the reference parser.")
    block = once(block, "level6-medium-seek(counts, input,", "level6-medium-seek(history, counts, input,")
    block = once(block, "level6-medium-lazy(found.counts, input,", "level6-medium-lazy(history, found.counts, input,")
    block = once(block, "level6-medium-block(counts<", "level6-medium-block(history<[u16]:1,98625>, counts<")
    block = once(block, "level6-medium-block(recorded.counts,", "level6-medium-block(history, recorded.counts,")
    block = once(block, "level6-medium-block(counts, input,", "level6-medium-block(history, counts, input,")
    block = once(block, "level6-medium-blocks(counts<", "level6-medium-blocks(history<[u16]:1,98625>, counts<")
    block = once(block, "level6-medium-blocks(level6-medium-reset-counts(", "level6-medium-blocks(history, level6-medium-reset-counts(")
    section = section[:start] + block + section[end:]
    section = once(section, "  history := level6-medium-increment(indexed, 256u64)",
                   "  counts := level6-medium-increment(level6-medium-empty-counts(), 256u64)")
    return once(section, "level6-medium-blocks(history, input, bytes,",
                "level6-medium-blocks(indexed, counts, input, bytes,")


def sliding_ordinals(section):
    section = once(section, "// An input of at most 32 KiB cannot slide its predecessor window.",
                   """// An input of at most 65,535 bytes has halfword ordinals. Once the
// window slides, reject ordinals more than 32,767 bytes behind the probe.""")
    section = (section.replace(":1,98625", ":1,131393").replace("98625u64", "131393u64")
               .replace("98624u64", "131392u64").replace("33090u64", "65858u64")
               .replace("32767u64", "65535u64"))
    section = once(section, "node<u64>, attempts<u64>, best<u64>, distance<u64>, tail-at<u64>, tail-key<u32>",
                   "node<u64>, cutoff<u64>, attempts<u64>, best<u64>, distance<u64>, tail-at<u64>, tail-key<u32>")
    section = once(section, "live := node != 0u64 && node <= position && best < nice",
                   "live := node > cutoff && node <= position && best < nice")
    section = once(section, "maximum, nice, next, attempts - 1u64, better, offset, tail, key",
                   "maximum, nice, next, cutoff, attempts - 1u64, better, offset, tail, key")
    for name, end_name in (("eligible-prefix", "ending-equals"), ("eligible-ending", "wide-candidate")):
        start = section.index(f"level6-medium-{name}(")
        end = section.index(f"level6-medium-{end_name}(", start)
        search = section[start:end]
        search = once(search, "node<u64>, attempts<u64>", "node<u64>, cutoff<u64>, attempts<u64>")
        search = once(search, "| 0u64 => 0u64\n        | next =>",
                      "| next => (next <= cutoff?\n          | true => 0u64\n          | false =>")
        search = once(search, "next, bits/wrapping-sub(attempts, 1u64)))",
                      "next, cutoff, bits/wrapping-sub(attempts, 1u64))))")
        section = section[:start] + search + section[end:]
    section = once(section, "node<u64>, attempts<u64>, best<u64>) => (out<u64>)",
                   "node<u64>, cutoff<u64>, attempts<u64>, best<u64>) => (out<u64>)")
    section = once(section, "ordinal > tail?", "ordinal > bits/wrapping-add(cutoff, tail)?")
    section = once(section, "prefix-readable(input, offset), node, attempts)",
                   "prefix-readable(input, offset), node, cutoff, attempts)")
    section = once(section, "input, query, required, node, attempts)", "input, query, required, node, cutoff, attempts)")
    section = once(section, "node<u64>, attempts<u64>, result<u64>) => (out<u64>)",
                   "node<u64>, cutoff<u64>, attempts<u64>, result<u64>) => (out<u64>)")
    section = once(section, "position, query, node, attempts, best)", "position, query, node, cutoff, attempts, best)")
    section = once(section, """        | 0u64 => match
        | next => level6-medium-resolved-probe(history, input, position, query, maximum, nice, next, bits/wrapping-sub(remaining, 1u64), match)))).""",
                   """        | next => (next <= cutoff?
          | true => match
          | false => level6-medium-resolved-probe(history, input, position, query, maximum, nice, next, cutoff, bits/wrapping-sub(remaining, 1u64), match))))).""")
    section = once(section, "  nice := bt-minimum(maximum, 65u64)\n  out := (maximum >= 8u64?",
                   """  nice := bt-minimum(maximum, 65u64)
  cutoff := bt-saturating-sub(position, 32767u64)
  out := (node <= cutoff? | true => 0u64 | false => (maximum >= 8u64?""")
    section = once(section, "maximum, nice, node, attempts, bits/shift-left-wrap(floor, 16u64)",
                   "maximum, nice, node, cutoff, attempts, bits/shift-left-wrap(floor, 16u64)")
    section = once(section, "maximum, nice, node, attempts, floor, 0u64, 0u64, 0u32)).",
                   "maximum, nice, node, cutoff, attempts, floor, 0u64, 0u64, 0u32))).")
    section = once(section, "bits/shift-left-wrap(recipe, 40u64)", "bits/shift-left-wrap(recipe, 41u64)")
    section = once(section, "bits/shift-right-wrap(token, 40u64)", "bits/shift-right-wrap(token, 41u64)")
    section = once(section, "bits/shift-left-wrap(slot, 57u64)", "bits/shift-left-wrap(slot, 58u64)")
    return once(section, "bits/shift-right-wrap(token, 57u64)", "bits/shift-right-wrap(token, 58u64)")


def writer(section):
    section = once(section, "bits/shift-left-wrap(recipe, 39u64)", "bits/shift-left-wrap(recipe, 40u64)")
    # With 15 position bits the recipe occupies bits 40 through 56.
    section = once(section, "begin + bits/and(bits/shift-right-wrap(token, 25u64), 16383u64)",
                   "bits/and(bits/shift-right-wrap(token, 25u64), 32767u64)")
    section = once(section, "bits/shift-right-wrap(token, 39u64)", "bits/shift-right-wrap(token, 40u64)")
    section = once(section, "level6-medium-write-compressed(bytes<[u8]>, input<[u8]>, end<u64>, tokens<[u64]>, priced<level6-short-priced-codes>, static<bool>)",
                   "level6-medium-write-compressed(bytes<[u8]>, bitbuf<u64>, bitcount<u64>, input<[u8]>, begin<u64>, end<u64>, tokens<[u64]>, priced<level6-short-priced-codes>, final<u64>, static<bool>)")
    section = once(section, "block-write-static-header(bytes, 0u64, 0u64, 1u64)",
                   "block-write-static-header(bytes, bitbuf, bitcount, final)")
    section = once(section, "block-write-dynamic-header(bytes, 0u64, 0u64, 1u64, priced.precode",
                   "block-write-dynamic-header(bytes, bitbuf, bitcount, final, priced.precode")
    section = once(section, "input, 0u64, end, 0u64, tokens, words, 0u64, count)",
                   "input, begin, end, begin, tokens, words, 0u64, count)")
    section = once(section, "level6-medium-price-flush(bytes<[u8]>, input<[u8]>, end<u64>, tokens<[u64]>, heads<[u16]:1,75856>)",
                   "level6-medium-price-flush(bytes<[u8]>, bitbuf<u64>, bitcount<u64>, input<[u8]>, begin<u64>, end<u64>, tokens<[u64]>, heads<[u16]:1,75856>, final<u64>)")
    section = once(section, "  stored := 40u64 + 8u64 * end",
                   "  stored := 35u64 + bits/and(bits/wrapping-sub(0u64, bitcount + 3u64), 7u64) + 8u64 * (end - begin)")
    section = once(section, "block-store-at(bytes, 0u64, 0u64, input, 0u64, end, 1u64)",
                   "block-store-at(bytes, bitbuf, bitcount, input, begin, end, final)")
    return once(section, "level6-medium-write-compressed(bytes, input, end, tokens, priced, kind == 1u64)",
                "level6-medium-write-compressed(bytes, bitbuf, bitcount, input, begin, end, tokens, priced, final, kind == 1u64)")


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--keep-indexed", action="store_true")
    cli.add_argument("--one-parser", action="store_true")
    cli.add_argument("--skip-small-events", action="store_true")
    cli.add_argument("--sized-history", action="store_true")
    cli.add_argument("--hoist-seek-limit", action="store_true")
    cli.add_argument("--separate-counts", action="store_true")
    cli.add_argument("--sliding-ordinals", action="store_true")
    cli.add_argument("--sort-only", action="store_true")
    cli.add_argument("--compact-sort", action="store_true")
    args = cli.parse_args()
    adjust_sort = compact_sort_alphabet if args.compact_sort else cover_sort_alphabet
    source = adjust_sort(args.origin.read_text())
    if args.sort_only:
        args.destination.write_text(source)
        return
    first = source.index("// One contiguous input below 10,000 bytes")
    indexed = source.index("// A distance occupies one halfword.", first)
    dispatch = source.index("level6-reference-compress-mixed(input<", indexed)
    section = source[first:indexed]
    start = section.index("<level6-medium-seek-result>")
    section = "// An input of at most 32 KiB cannot slide its predecessor window.\n" + section[start:]
    section = once(section, "position<u64>, end<u64>, floor<u64>) => (out<level6-medium-seek-result>)",
                   "position<u64>, end<u64>, limit<u64>, floor<u64>) => (out<level6-medium-seek-result>)")
    section = once(section, "last := bits/wrapping-sub(end, 4u64)", "last := bt-minimum(limit, bits/wrapping-sub(end, 4u64))")
    section = once(section, "bits/wrapping-add(position, 1u64), end, floor)",
                   "bits/wrapping-add(position, 1u64), end, limit, floor)")
    section = once(section, "level6-medium-tally-tail(history, input, position, end), position: position, word: 0u64",
                   "level6-medium-tally-tail(history, input, position, limit), position: limit, word: 0u64")
    section = once(section, "level6-medium-seek(history, input, position, end, floor)",
                   "level6-medium-seek(history, input, position, end, end, floor)")
    section = writer(section)
    marker = "level6-compress-medium(input<"
    section = once(section, marker, lookup_classes(source) + ADAPTIVE + marker)
    section = once(section, "  minimum := level6-initial-minimum(input, 0u64, length)\n  tokens :=",
                   "  tokens :=")
    section = once(section, "  parsed := level6-medium-parse(history, input, tokens, 0u64, length, minimum - 1u64)\n"
                   "  bytes := sequence/reserve(output, deflate-compress-bound(length))\n"
                   "  stream := level6-medium-price-flush(bytes, input, length, parsed.tokens, parsed.history)",
                   """  bytes := sequence/reserve(output, deflate-compress-bound(length))
  stream := (length < 10000u64?
    | true => level6-medium-only-block(history, input, bytes, tokens, length)
    | false => level6-medium-blocks(history, input, bytes, 0u64, 0u64, tokens, 0u64, length))""")
    if args.one_parser:
        short = section.index("level6-medium-parse(history<")
        after_short = section.index("level6-medium-empty-history()", short)
        section = section[:short] + section[after_short:]
        short = section.index("level6-medium-only-block(history<")
        after_short = section.index("level6-compress-medium(input<", short)
        section = section[:short] + section[after_short:]
        section = once(section, """  stream := (length < 10000u64?
    | true => level6-medium-only-block(history, input, bytes, tokens, length)
    | false => level6-medium-blocks(history, input, bytes, 0u64, 0u64, tokens, 0u64, length))""",
                       "  stream := level6-medium-blocks(history, input, bytes, 0u64, 0u64, tokens, 0u64, length)")
    tail = source[dispatch:]
    if args.keep_indexed:
        tail = once(tail, "length < 10000u64?", "length <= 32768u64?")
    else:
        tail = once(tail, """length < 10000u64?
        | true => level6-compress-medium(input, output, length)
        | false => (length <= 1048576u64?
        | true => level6-indexed-compress(input, output)
        | false => level6-reference-compress(input, output))))).""",
                    """length <= 32768u64?
        | true => level6-compress-medium(input, output, length)
        | false => level6-reference-compress(input, output)))).""")
    preserved = source[indexed:dispatch] if args.keep_indexed else ""
    section = medium_geometry(section)
    if args.skip_small_events:
        section = skip_small_events(section)
    if args.hoist_seek_limit:
        section = hoist_seek_limit(section)
    if args.separate_counts:
        section = separate_counts(section)
    if args.sliding_ordinals:
        section = sliding_ordinals(section)
        tail = once(tail, "length <= 32768u64?", "length <= 65535u64?")
    if args.sized_history:
        section = sized_history(section)
    args.destination.write_text(source[:first] + section + preserved + tail)


if __name__ == "__main__":
    main()
