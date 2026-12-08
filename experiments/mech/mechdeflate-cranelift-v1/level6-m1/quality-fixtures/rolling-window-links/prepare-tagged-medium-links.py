"""Cache each predecessor's packed prefix in the medium parser's index."""

from argparse import ArgumentParser
from pathlib import Path


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


INDEX = """// The upper half of the hash selects the bucket. The odd multiplier
// permutes four-byte words, so the lower half identifies an exact key
// within that bucket. Each link also carries the next four input bytes.
<level6-medium-indexed> := <{heads<[u16]:1,65536> links<[u64]:1,10320>}>

level6-medium-tag(word<u64>, mixed<u64>) => (out<u64>) :=
  low := bits/shift-left-wrap(bits/and(mixed, 65535u64), 16u64)
  high := bits/and(word, 18446744069414584320u64)
  out := bits/or(high, low).

level6-medium-tagged-insert(heads<[u16]:1,65536>, links<[u64]:1,10320>, position<u64>, word<u64>, seeded<bool>) => (out<level6-medium-indexed>) :=
  mixed := level6-mix-key(bt-narrow32(word))
  hash := bits/shift-right-wrap(mixed, 16u64)
  bucket := (seeded? | true => 1u64 | false => bits/wrapping-add(hash, 1u64))
  successor := bt-word16(heads[bucket])
  slot := (successor != 0u64? | true => successor | false => 10000u64)
  ordinal := bits/wrapping-add(position, 1u64)
  valid := (!seeded || hash == 0u64? | true => 16384u64 | false => 0u64)
  entry := bits/or(level6-medium-tag(word, mixed), bits/or(valid, ordinal))
  ~next-heads := heads
  next-heads[bucket] = bt-narrow16(ordinal)
  ~next-links := links
  next-links[slot] = entry
  out := {heads: next-heads, links: next-links}.

level6-medium-tagged-four(heads<[u16]:1,65536>, links<[u64]:1,10320>, input<[u8]>, at<u64>) => (out<level6-medium-indexed>) :=
  c := bits/wrapping-add(at, 2u64)
  d := bits/wrapping-add(at, 3u64)
  b := bits/wrapping-add(at, 1u64)
  fourth := level6-medium-tagged-insert(heads, links, d, word-readable(input, d), false)
  third := level6-medium-tagged-insert(fourth.heads, fourth.links, c, word-readable(input, c), false)
  second := level6-medium-tagged-insert(third.heads, third.links, b, word-readable(input, b), false)
  out := level6-medium-tagged-insert(second.heads, second.links, at, word-readable(input, at), false).

level6-medium-tagged-build(heads<[u16]:1,65536>, links<[u64]:1,10320>, input<[u8]>, stop<u64>, end<u64>) => (out<[u64]:1,10320>) :=
  four := stop >= 5u64 && stop <= end - 7u64
  last := stop == 1u64
  at := (four? | true => bits/wrapping-sub(stop, 4u64) | false => bits/wrapping-sub(stop, 1u64))
  next := (four?
    | true => level6-medium-tagged-four(heads, links, input, at)
    | false => level6-medium-tagged-insert(heads, links, at, (stop <= end - 7u64?
      | true => word-readable(input, at)
      | false => bt-word32(prefix-readable(input, at))), last))
  out := (last? | true => next.links | false => level6-medium-tagged-build(next.heads, next.links, input, at, end)).

level6-medium-tagged-heads() => (out<[u16]:1,65536>) :=
  out := [0u16 | at <- 0u64..=65535u64].

level6-medium-ordinal(entry<u64>) => (out<u64>) :=
  out := bits/and(entry, 16383u64).

"""


SEARCH = """// The tag comparison includes the validity bit for the artificial seed.
// The first four bytes were proved equal before measuring a mismatch
// within the cached suffix. Only a match reaching byte eight extends.
level6-medium-cached-prefix(history<[u64]:1,10320>, query<u64>, required<u64>, entry<u64>, attempts<u64>) => (out<u64>) :=
  node := level6-medium-ordinal(entry)
  delta := bits/xor(query, entry)
  matched := bits/and(delta, required) == 0u64
  follow := !matched && attempts > 1u64
  next := (follow? | true => history[node] | false => 0u64)
  out := (matched?
    | true => level6-medium-prefix-record(bits/and(delta, 18446744069414584320u64), node, attempts)
    | false => (next != 0u64?
      | true => level6-medium-cached-prefix(history, query, required, next, bits/wrapping-sub(attempts, 1u64))
      | false => 0u64)).

level6-medium-cached-ending(history<[u64]:1,10320>, input<[u8]>, query<u64>, tail<u64>, ending<u32>, entry<u64>, attempts<u64>) => (out<u64>) :=
  node := level6-medium-ordinal(entry)
  prior := bits/wrapping-sub(node, 1u64)
  prefix := bits/and(bits/xor(entry, query), 18446744073709486080u64) == 0u64
  valid := bits/and(entry, 16384u64) != 0u64
  matched := ((prefix && valid)? | true => prefix-readable(input, bits/wrapping-add(prior, tail)) == ending | false => false)
  next := ((!matched && attempts > 1u64)? | true => history[node] | false => 0u64)
  out := (matched?
    | true => level6-reference-found(node, attempts)
    | false => (next != 0u64?
      | true => level6-medium-cached-ending(history, input, query, tail, ending, next, bits/wrapping-sub(attempts, 1u64))
      | false => 0u64)).

level6-medium-wide-candidate(history<[u64]:1,10320>, input<[u8]>, position<u64>, query<u64>, entry<u64>, attempts<u64>, best<u64>) => (out<u64>) :=
  longer := best >= 8u64
  mask-shift := bits/wrapping-sub(56u64, bits/shift-left-wrap(best, 3u64))
  bytes := bits/and(bits/shift-right-wrap(18446744073709551615u64, mask-shift), 18446744069414584320u64)
  required := bits/or(bytes, 4294918144u64)
  tail := bt-saturating-sub(best, 3u64)
  offset := bits/wrapping-add(position, tail)
  ordinal := (tail != 0u64? | true => level6-medium-ordinal(history[bits/wrapping-add(offset, 1u64)]) | false => bits/wrapping-add(position, 1u64))
  out := (ordinal > tail?
    | true => (longer?
      | true => level6-medium-cached-ending(history, input, query, tail, prefix-readable(input, offset), entry, attempts)
      | false => level6-medium-cached-prefix(history, query, required, entry, attempts))
    | false => 0u64).

"""


def build_source(source):
    begin = source.index("<level6-medium-seek-result> :=")
    end = source.index("level6-reference-compress-mixed(input<", begin)
    section = source[begin:end].replace("[u16]:1,75856", "[u64]:1,10320").replace("75537u64", "10001u64")
    a = section.index("// The backward scan")
    b = section.index("level6-medium-increment(history<", a)
    section = section[:a] + INDEX + section[b:]
    section = once(section, "  count := bt-word16(history[slot])\n  ~updated := history\n  updated[slot] = bt-narrow16(bits/wrapping-add(count, 1u64))",
                   "  count := history[slot]\n  ~updated := history\n  updated[slot] = bits/wrapping-add(count, 1u64)")
    a = section.index("level6-medium-eligible-prefix(history<", section.index("level6-medium-prefix-record("))
    b = section.index("level6-medium-wide-walk(history<", a)
    section = section[:a] + SEARCH + section[b:]
    section = once(section, "bt-word16(history[bits/wrapping-add(65536u64, node)])", "level6-medium-ordinal(history[node])")
    a = section.index("level6-medium-wide-walk(history<")
    b = section.index("level6-medium-seek(history<", a)
    walk = section[a:b]
    walk = once(walk, "node<u64>, attempts<u64>, best", "entry<u64>, attempts<u64>, best")
    walk = once(walk, "  visiting := node != 0u64 && best < nice", "  visiting := entry != 0u64 && best < nice")
    walk = once(walk, "position, query, node, attempts, best)", "position, query, entry, attempts, best)")
    walk = once(walk, "bt-word16(history[bits/wrapping-add(65536u64, ordinal)])", "history[ordinal]")
    walk = once(walk, "  node := bt-word16(history[bits/wrapping-add(65537u64, position)])", """  entry := history[bits/wrapping-add(position, 1u64)]
  node := level6-medium-ordinal(entry)
  tag := bits/or(level6-medium-tag(query, level6-mix-key(bt-narrow32(query))), 16384u64)""")
    walk = once(walk, "level6-medium-wide-walk(history, input, position, query, maximum, nice, node, attempts, floor, 0u64)",
                "level6-medium-wide-walk(history, input, position, tag, maximum, nice, entry, attempts, floor, 0u64)")
    section = section[:a] + walk + section[b:]
    section = once(section, "  out := [0u16 | i <- 0u64..=75855u64].", "  out := [0u64 | i <- 0u64..=10319u64].")
    for slot in ("slot", "bits/wrapping-add(slot, 1u64)", "bits/wrapping-add(slot, 2u64)", "bits/wrapping-add(slot, 3u64)"):
        section = once(section, f"bt-word16(heads[{slot}])", f"heads[{slot}]")
    section = once(section, """  final-key := length - 4u64
  started := level6-medium-reverse-key(initial, final-key, prefix-readable(input, final-key))
  indexed := level6-medium-reverse-index(started, input, final-key)""",
        "  indexed := level6-medium-tagged-build(level6-medium-tagged-heads(), initial, input, length - 3u64, length)")
    return source[:begin] + section + source[end:]


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    args.destination.write_text(build_source(args.origin.read_text()))


if __name__ == "__main__":
    main()
