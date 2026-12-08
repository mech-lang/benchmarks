"""Decode each halfword predecessor in the window of the original query."""

from argparse import ArgumentParser
from pathlib import Path


PART = """// The stored low halfword is the predecessor's one-based position
// plus 32,767. Subtract the query ordinal modulo 65,536 to locate
// the predecessor relative to the oldest admissible position.
// A missing link stores the current zero-based position. It and
// expired predecessors yield relative offsets of at least 32,767.
level6-indexed-relative(links<[u16]:1,_>, ordinal<u64>, query<u64>) => (out<u64>) :=
  stored := bt-word16(links[ordinal])
  out := bits/and(bits/wrapping-sub(stored, query), 65535u64).

level6-indexed-prefix(links<[u16]:1,_>, input<[u8]>, origin<u64>, query<u64>, key<u32>, relative<u64>, attempts<u64>) => (out<u64>) :=
  prior := bits/wrapping-add(origin, relative)
  out := (prefix-readable(input, prior) == key?
    | true => level6-reference-found(relative, attempts)
    | false => (attempts > 1u64?
      | true => (level6-indexed-relative(links, bits/wrapping-add(prior, 1u64), query)?
        | next => (next < 32767u64?
          | true => level6-indexed-prefix(links, input, origin, query, key, next, bits/wrapping-sub(attempts, 1u64))
          | false => 0u64))
      | false => 0u64)).

level6-indexed-suffix-equals(input<[u8]>, prior<u64>, key<u32>, tail<u64>, tail-key<u32>) => (out<bool>) :=
  out := (prefix-readable(input, bits/wrapping-add(prior, tail)) == tail-key?
    | true => prefix-readable(input, prior) == key
    | false => false).

level6-indexed-suffix(links<[u16]:1,_>, input<[u8]>, origin<u64>, query<u64>, key<u32>, tail<u64>, tail-key<u32>, relative<u64>, attempts<u64>) => (out<u64>) :=
  prior := bits/wrapping-add(origin, relative)
  out := (level6-indexed-suffix-equals(input, prior, key, tail, tail-key)?
    | true => level6-reference-found(relative, attempts)
    | false => (attempts > 1u64?
      | true => (level6-indexed-relative(links, bits/wrapping-add(prior, 1u64), query)?
        | next => (next < 32767u64?
          | true => level6-indexed-suffix(links, input, origin, query, key, tail, tail-key, next, bits/wrapping-sub(attempts, 1u64))
          | false => 0u64))
      | false => 0u64)).

level6-indexed-ending(links<[u16]:1,_>, input<[u8]>, position<u64>, origin<u64>, query<u64>, key<u32>, tail<u64>, relative<u64>, attempts<u64>) => (out<u64>) :=
  at := bits/wrapping-add(position, tail)
  end-query := bits/wrapping-add(at, 1u64)
  older := level6-indexed-relative(links, end-query, end-query)
  out := (older < 32767u64?
    | true => level6-indexed-suffix(links, input, origin, query, key, tail, prefix-readable(input, at), relative, attempts)
    | false => 0u64).

<level6-indexed-match> := <{links<[u16]:1,_> input<[u8]> length<u64> distance<u64>}>

level6-indexed-search(links<[u16]:1,_>, input<[u8]>, position<u64>, origin<u64>, query<u64>, key<u32>, relative<u64>, attempts<u64>, best<u64>, offset<u64>, maximum<u64>, nice<u64>) => (out<level6-indexed-match>) :=
  tail := bt-saturating-sub(best, 3u64)
  found := (best < nice?
    | true => (tail != 0u64?
      | true => level6-indexed-ending(links, input, position, origin, query, key, tail, relative, attempts)
      | false => level6-indexed-prefix(links, input, origin, query, key, relative, attempts))
    | false => 0u64)
  selected := bits/and(found, 65535u64)
  remaining := bits/shift-right-wrap(found, 16u64)
  prior := bits/wrapping-add(origin, selected)
  width := (remaining != 0u64? | true => extend-length(input, position, prior, 4u64, maximum) | false => best)
  improved := width > best
  result := (improved? | true => width | false => best)
  chosen := (improved? | true => bits/wrapping-sub(32767u64, selected) | false => offset)
  next := ((result < nice && remaining > 1u64)?
    | true => level6-indexed-relative(links, bits/wrapping-add(prior, 1u64), query)
    | false => 32767u64)
  out := (next < 32767u64?
    | true => level6-indexed-search(links, input, position, origin, query, key, next, bits/wrapping-sub(remaining, 1u64), result, chosen, maximum, nice)
    | false => {links: links, input: input, length: result, distance: chosen}).

level6-indexed-probe(links<[u16]:1,_>, input<[u8]>, position<u64>, input-length<u64>, floor<u64>, attempts<u64>) => (out<level6-indexed-match>) :=
  maximum := bt-minimum(bits/wrapping-sub(input-length, position), 258u64)
  query := bits/wrapping-add(position, 1u64)
  origin := bits/wrapping-sub(position, 32767u64)
  relative := (maximum >= 5u64? | true => level6-indexed-relative(links, query, query) | false => 32767u64)
  out := (relative < 32767u64?
    | true => level6-indexed-search(links, input, position, origin, query, prefix-readable(input, position), relative, attempts, floor, 0u64, maximum, bt-minimum(maximum, 65u64))
    | false => {links: links, input: input, length: floor, distance: 0u64}).

"""


def replace(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    source = args.origin.read_text()
    first = source.index("level6-indexed-current(links<")
    last = source.index("<level6-indexed-step> :=", first)
    source = source[:first] + PART + source[last:]
    source = replace(source, """// A distance occupies one halfword. The excluded distance 32,768
// represents an absent predecessor, so adding it to a live distance
// always falls outside the usable window.""",
                     "// Store the predecessor's biased position as one halfword.")
    source = replace(source, "  kept := (distance < 32768u64? | true => distance | false => 32768u64)",
                     "  kept := (distance < 32768u64? | true => previous | false => position)")
    source = replace(source, """  ~empty := [0u16 | i <- 0u64..=stop, i < stop]
  empty[1u64] = 32768u16""", "  empty := [0u16 | i <- 0u64..=stop, i < stop]")
    args.destination.write_text(source)


if __name__ == "__main__":
    main()
