"""Skip to the next candidate with the required two bytes after its prefix."""

from argparse import ArgumentParser
from pathlib import Path


INDEX = """// The primary heads keep the reference chain and its rank. A secondary
// head is indexed by the original bucket and two bytes after the key.
// Multiplication by an odd constant permutes this 32-bit key. The
// secondary bucket plus the saved low half identifies the whole key.
<level6-indexed-links> := <{heads<[u64]:1,131072> links<[u64]:1,_>}>

level6-indexed-suffix-slot(bucket<u64>, following<u64>) => (out<u64>) :=
  key := bits/or(bits/shift-left-wrap(bucket, 16u64), following)
  out := bits/and(bits/wrapping-mul(key, 506832829u64), 4294967295u64).

level6-indexed-head-slot(mixed<u64>) => (out<u64>) :=
  out := bits/wrapping-add(65537u64, bits/shift-right-wrap(mixed, 16u64)).

level6-indexed-following(input<[u8]>, at<u64>) => (out<u64>) :=
  lo := byte(input, at)
  hi := byte(input, bits/wrapping-add(at, 1u64))
  out := bits/or(lo, bits/shift-left-wrap(hi, 8u64)).

level6-indexed-insert(heads<[u64]:1,131072>, links<[u64]:1,_>, position<u64>, word<u64>) => (out<level6-indexed-links>) :=
  bucket := level6-medium-hash(word)
  head-slot := bits/wrapping-add(bucket, 1u64)
  following := bits/and(bits/shift-right-wrap(word, 32u64), 65535u64)
  mixed := level6-indexed-suffix-slot(bucket, following)
  secondary-slot := level6-indexed-head-slot(mixed)
  fingerprint := bits/and(mixed, 65535u64)
  previous := heads[head-slot]
  secondary := heads[secondary-slot]
  ordinal := bits/wrapping-add(position, 32768u64)
  rank := bits/wrapping-add(bits/shift-right-wrap(previous, 21u64), 1u64)
  head := bits/or(ordinal, bits/shift-left-wrap(rank, 21u64))
  step := bits/wrapping-sub(ordinal, bits/and(previous, 2097151u64))
  gap := bt-minimum(step, 32768u64)
  jump := bits/wrapping-sub(ordinal, bits/and(secondary, 2097151u64))
  ranks := bits/wrapping-sub(rank, bits/and(bits/shift-right-wrap(secondary, 21u64), 2097151u64))
  same := secondary != 0u64 && bits/shift-right-wrap(secondary, 42u64) == fingerprint
  live := same && jump < 32768u64 && ranks < 36u64
  skip := (live? | true => ranks | false => ((same || secondary == 0u64)? | true => 36u64 | false => 0u64))
  jump-bits := (live? | true => bits/shift-left-wrap(jump, 16u64) | false => 0u64)
  packed := bits/or(bits/or(gap, jump-bits), bits/or(bits/shift-left-wrap(skip, 32u64), bits/shift-left-wrap(following, 40u64)))
  ~next := heads
  next[head-slot] = head
  next[secondary-slot] = bits/or(head, bits/shift-left-wrap(fingerprint, 42u64))
  ~written := links
  written[bits/wrapping-add(position, 1u64)] = packed
  out := {heads: next, links: written}.

level6-indexed-four(heads<[u64]:1,131072>, links<[u64]:1,_>, position<u64>, word<u64>, ninth<u64>) => (out<level6-indexed-links>) :=
  a := level6-indexed-insert(heads, links, position, word)
  b := level6-indexed-insert(a.heads, a.links, bits/wrapping-add(position, 1u64), bits/shift-right-wrap(word, 8u64))
  c := level6-indexed-insert(b.heads, b.links, bits/wrapping-add(position, 2u64), bits/shift-right-wrap(word, 16u64))
  last := bits/or(bits/shift-right-wrap(word, 24u64), bits/shift-left-wrap(ninth, 40u64))
  out := level6-indexed-insert(c.heads, c.links, bits/wrapping-add(position, 3u64), last).

level6-indexed-insert-tail(heads<[u64]:1,131072>, links<[u64]:1,_>, input<[u8]>, position<u64>) => (out<level6-indexed-links>) :=
  key := bt-word32(prefix-readable(input, position))
  following := level6-indexed-following(input, bits/wrapping-add(position, 4u64))
  out := level6-indexed-insert(heads, links, position, bits/or(key, bits/shift-left-wrap(following, 32u64))).

level6-indexed-build(heads<[u64]:1,131072>, links<[u64]:1,_>, input<[u8]>, position<u64>, stop<u64>) => (out<[u64]:1,_>) :=
  more := position < stop
  large := more && stop - position >= 6u64
  next := (large?
    | true => level6-indexed-four(heads, links, position, word-readable(input, position), byte-readable(input, bits/wrapping-add(position, 8u64)))
    | false => (more?
      | true => level6-indexed-insert-tail(heads, links, input, position)
      | false => {heads: heads, links: links}))
  step := (large? | true => 4u64 | false => 1u64)
  out := (more?
    | true => level6-indexed-build(next.heads, next.links, input, bits/wrapping-add(position, step), stop)
    | false => next.links).

level6-indexed-empty-heads() => (out<[u64]:1,131072>) :=
  out := [0u64 | i <- 0u64..=131071u64].

level6-indexed-seed(heads<[u64]:1,131072>, following<u64>) => (out<[u64]:1,131072>) :=
  mixed := level6-indexed-suffix-slot(0u64, following)
  head := bits/or(32768u64, bits/shift-left-wrap(1u64, 21u64))
  ~next := heads
  next[1u64] = head
  next[level6-indexed-head-slot(mixed)] = bits/or(head, bits/shift-left-wrap(bits/and(mixed, 65535u64), 42u64))
  out := next.

level6-indexed-seeded-heads(input<[u8]>, following<u64>) => (out<[u64]:1,131072>) :=
  heads := level6-indexed-empty-heads()
  key := prefix-readable(input, 0u64)
  out := (lz-hash(key, 16u64) == 0u64? | true => level6-indexed-seed(heads, following) | false => heads).

"""

SCAN = """level6-indexed-current(links<[u64]:1,_>, position<u64>) => (out<u64>) :=
  out := links[bits/wrapping-add(position, 1u64)].

level6-indexed-gap(row<u64>) => (out<u64>) :=
  out := bits/and(row, 65535u64).

level6-indexed-advance(row<u64>, distance<u64>, attempts<u64>, allowed<bool>) => (out<u64>) :=
  skip := bits/and(bits/shift-right-wrap(row, 32u64), 255u64)
  grouped := allowed && skip != 0u64
  gap := (grouped? | true => bits/and(bits/shift-right-wrap(row, 16u64), 65535u64) | false => level6-indexed-gap(row))
  consumed := (grouped? | true => skip | false => 1u64)
  next := bits/wrapping-add(distance, gap)
  out := ((next < 32768u64 && attempts > consumed)?
    | true => level6-reference-found(next, bits/wrapping-sub(attempts, consumed))
    | false => 0u64).

level6-indexed-prefix(links<[u64]:1,_>, input<[u8]>, position<u64>, key<u32>, entry<u64>) => (out<u64>) :=
  distance := level6-indexed-gap(entry)
  attempts := bits/shift-right-wrap(entry, 16u64)
  prior := bits/wrapping-sub(position, distance)
  out := (prefix-readable(input, prior) == key?
    | true => entry
    | false => (attempts > 1u64?
      | true => (level6-indexed-advance(level6-indexed-current(links, prior), distance, attempts, false)?
        | 0u64 => 0u64
        | next => level6-indexed-prefix(links, input, position, key, next))
      | false => 0u64)).

level6-indexed-suffix(links<[u64]:1,_>, input<[u8]>, position<u64>, key<u32>, tail<u64>, tail-key<u32>, following<u64>, entry<u64>) => (out<u64>) :=
  distance := level6-indexed-gap(entry)
  attempts := bits/shift-right-wrap(entry, 16u64)
  prior := bits/wrapping-sub(position, distance)
  row := level6-indexed-current(links, prior)
  cached := bits/shift-right-wrap(row, 40u64)
  same := cached == following
  first := bits/and(bits/xor(cached, following), 255u64) == 0u64
  ending := (tail?
    | 1u64 => first
    | 2u64 => same
    | * => (same? | true => prefix-readable(input, bits/wrapping-add(prior, tail)) == tail-key | false => false))
  matched := (ending? | true => prefix-readable(input, prior) == key | false => false)
  out := (matched?
    | true => entry
    | false => (attempts > 1u64?
      | true => (level6-indexed-advance(row, distance, attempts, tail >= 2u64 && same)?
        | 0u64 => 0u64
        | next => level6-indexed-suffix(links, input, position, key, tail, tail-key, following, next))
      | false => 0u64)).

level6-indexed-ending(links<[u64]:1,_>, input<[u8]>, position<u64>, key<u32>, tail<u64>, following<u64>, entry<u64>) => (out<u64>) :=
  at := bits/wrapping-add(position, tail)
  older := level6-indexed-gap(level6-indexed-current(links, at))
  tail-key := (older < 32768u64 && tail > 2u64? | true => prefix-readable(input, at) | false => 0u32)
  out := (older < 32768u64?
    | true => level6-indexed-suffix(links, input, position, key, tail, tail-key, following, entry)
    | false => 0u64).

<level6-indexed-match> := <{links<[u64]:1,_> input<[u8]> length<u64> distance<u64>}>

level6-indexed-search(links<[u64]:1,_>, input<[u8]>, position<u64>, key<u32>, entry<u64>, following<u64>, best<u64>, offset<u64>, maximum<u64>, nice<u64>) => (out<level6-indexed-match>) :=
  tail := bt-saturating-sub(best, 3u64)
  found := (best < nice?
    | true => (tail != 0u64?
      | true => level6-indexed-ending(links, input, position, key, tail, following, entry)
      | false => level6-indexed-prefix(links, input, position, key, entry))
    | false => 0u64)
  selected := level6-indexed-gap(found)
  remaining := bits/shift-right-wrap(found, 16u64)
  prior := bits/wrapping-sub(position, selected)
  width := (remaining != 0u64? | true => extend-length(input, position, prior, 4u64, maximum) | false => best)
  improved := width > best
  result := (improved? | true => width | false => best)
  chosen := (improved? | true => selected | false => offset)
  next := ((result < nice && remaining > 1u64)?
    | true => level6-indexed-advance(level6-indexed-current(links, prior), selected, remaining, width >= 6u64)
    | false => 0u64)
  out := (next != 0u64?
    | true => level6-indexed-search(links, input, position, key, next, following, result, chosen, maximum, nice)
    | false => {links: links, input: input, length: result, distance: chosen}).

level6-indexed-probe(links<[u64]:1,_>, input<[u8]>, position<u64>, input-length<u64>, floor<u64>, attempts<u64>) => (out<level6-indexed-match>) :=
  maximum := bt-minimum(bits/wrapping-sub(input-length, position), 258u64)
  row := (maximum >= 5u64? | true => level6-indexed-current(links, position) | false => 32768u64)
  following := bits/shift-right-wrap(row, 40u64)
  entry := level6-indexed-advance(row, 0u64, bits/wrapping-add(attempts, 1u64), floor >= 5u64)
  out := (entry != 0u64?
    | true => level6-indexed-search(links, input, position, prefix-readable(input, position), entry, following, floor, 0u64, maximum, bt-minimum(maximum, 65u64))
    | false => {links: links, input: input, length: floor, distance: 0u64}).

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index("// A distance occupies one halfword.")
    rest = source.index("<level6-indexed-step> :=", start)
    end = source.index("level6-reference-compress-mixed(input<", rest)
    parser = source[rest:end].replace("[u16]:1,_", "[u64]:1,_")
    old = """  ~empty := [0u16 | i <- 0u64..=stop, i < stop]
  empty[1u64] = 32768u16
  links := level6-indexed-build(level6-indexed-seeded-heads(), empty, input, 1u64, stop)"""
    initial = """  ~empty := [0u64 | i <- 0u64..=stop, i < stop]
  following := level6-indexed-following(input, 4u64)
  empty[1u64] = bits/or(32768u64, bits/shift-left-wrap(following, 40u64))
  links := level6-indexed-build(level6-indexed-seeded-heads(input, following), empty, input, 1u64, stop)"""
    assert parser.count(old) == 1
    args.destination.write_text(source[:start] + INDEX + SCAN + parser.replace(old, initial) + source[end:])


if __name__ == "__main__":
    main()
