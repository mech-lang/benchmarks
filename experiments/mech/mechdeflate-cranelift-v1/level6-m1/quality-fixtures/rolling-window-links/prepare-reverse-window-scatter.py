"""Build the sliding-distance row backward and leave absent links at zero."""

from argparse import ArgumentParser
from pathlib import Path


INDEX = """// The backward search holds the nearest future position for each
// bucket. Each live successor receives the distance to its predecessor.
// A distance outside the window leaves that successor's cell at zero.
<level6-indexed-links> := <{heads<[u32]:1,65536> links<[u16]>}>

level6-indexed-reverse-link(links<[u16]>, future<u64>, distance<u64>) => (out<[u16]>) :=
  ~written := links
  written[future] = bt-narrow16(distance)
  out := written.

level6-indexed-reverse-insert(heads<[u32]:1,65536>, links<[u16]>, position<u64>, bucket<u64>) => (out<level6-indexed-links>) :=
  ordinal := bits/wrapping-add(position, 1u64)
  future := bt-word32(heads[bucket])
  distance := bits/wrapping-sub(future, ordinal)
  ~next := heads
  next[bucket] = bt-narrow32(ordinal)
  updated := (distance < 32768u64? | true => level6-indexed-reverse-link(links, future, distance) | false => links)
  out := {heads: next, links: updated}.

level6-indexed-reverse-key(heads<[u32]:1,65536>, links<[u16]>, position<u64>, key<u32>) => (out<level6-indexed-links>) :=
  bucket := bits/wrapping-add(lz-hash(key, 16u64), 1u64)
  out := level6-indexed-reverse-insert(heads, links, position, bucket).

level6-indexed-reverse-four(heads<[u32]:1,65536>, links<[u16]>, position<u64>, word<u64>) => (out<level6-indexed-links>) :=
  d := level6-indexed-reverse-key(heads, links, bits/wrapping-add(position, 3u64), bt-narrow32(bits/shift-right-wrap(word, 24u64)))
  c := level6-indexed-reverse-key(d.heads, d.links, bits/wrapping-add(position, 2u64), bt-narrow32(bits/shift-right-wrap(word, 16u64)))
  b := level6-indexed-reverse-key(c.heads, c.links, bits/wrapping-add(position, 1u64), bt-narrow32(bits/shift-right-wrap(word, 8u64)))
  out := level6-indexed-reverse-key(b.heads, b.links, position, bt-narrow32(word)).

level6-indexed-reverse-build(heads<[u32]:1,65536>, links<[u16]>, input<[u8]>, stop<u64>, end<u64>) => (out<[u16]>) :=
  last := stop == 1u64
  four := stop >= 5u64 && stop <= end - 4u64
  at := (four? | true => bits/wrapping-sub(stop, 4u64) | false => bits/wrapping-sub(stop, 1u64))
  next := (four?
    | true => level6-indexed-reverse-four(heads, links, at, word-readable(input, at))
    | false => (last?
      | true => level6-indexed-reverse-insert(heads, links, 0u64, 1u64)
      | false => level6-indexed-reverse-key(heads, links, at, prefix-readable(input, at))))
  out := (last? | true => next.links | false => level6-indexed-reverse-build(next.heads, next.links, input, at, end)).

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--sink", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    begin = source.index("// A distance occupies one halfword.")
    end = source.index("level6-indexed-empty-heads()", begin)
    index = INDEX
    if args.sink:
        index = index.replace(
            "  updated := (distance < 32768u64? | true => level6-indexed-reverse-link(links, future, distance) | false => links)",
            """  slot := (distance < 32768u64? | true => future | false => sequence/length(links))
  updated := level6-indexed-reverse-link(links, slot, distance)""")
    source = source[:begin] + index + source[end:]
    old = "level6-indexed-build(level6-indexed-empty-heads(), empty, input, 0u64, stop)"
    assert source.count(old) == 1
    source = source.replace(old, "level6-indexed-reverse-build(level6-indexed-empty-heads(), empty, input, stop, length)")
    if args.sink:
        old = "  empty := [0u16 | i <- 0u64..=stop, i < stop]"
        assert source.count(old) == 1
        source = source.replace(old, "  empty := [0u16 | i <- 0u64..=stop]")
    args.destination.write_text(source)


if __name__ == "__main__":
    main()
