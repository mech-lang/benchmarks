"""Reuse eight checked prefix bytes in the indexed sliding-window search."""

from argparse import ArgumentParser
from pathlib import Path


WIDE = """// For floors below eight, one XOR tests the required prefix and
// records its exact width. The distance row keeps the original chain
// order and window cutoff, including candidates rejected by the mask.
level6-indexed-wide-prefix(links<[u16]:1,_>, input<[u8]>, position<u64>, query<u64>, mask<u64>, distance<u64>, attempts<u64>) => (out<u64>) :=
  prior := bits/wrapping-sub(position, distance)
  difference := bits/xor(query, word-readable(input, prior))
  out := (bits/and(difference, mask) == 0u64?
    | true => level6-medium-prefix-record(difference, distance, attempts)
    | false => (attempts > 1u64?
      | true => (level6-indexed-next(links, prior, distance)?
        | 0u64 => 0u64
        | next => level6-indexed-wide-prefix(links, input, position, query, mask, next, bits/wrapping-sub(attempts, 1u64)))
      | false => 0u64)).

level6-indexed-wide-ending-equals(input<[u8]>, prior<u64>, query<u64>, tail<u64>, ending<u32>) => (out<bool>) :=
  out := (prefix-readable(input, bits/wrapping-add(prior, tail)) == ending?
    | true => word-readable(input, prior) == query
    | false => false).

level6-indexed-wide-ending(links<[u16]:1,_>, input<[u8]>, position<u64>, query<u64>, tail<u64>, ending<u32>, distance<u64>, attempts<u64>) => (out<u64>) :=
  prior := bits/wrapping-sub(position, distance)
  out := (level6-indexed-wide-ending-equals(input, prior, query, tail, ending)?
    | true => level6-reference-found(distance, attempts)
    | false => (attempts > 1u64?
      | true => (level6-indexed-next(links, prior, distance)?
        | 0u64 => 0u64
        | next => level6-indexed-wide-ending(links, input, position, query, tail, ending, next, bits/wrapping-sub(attempts, 1u64)))
      | false => 0u64)).

level6-indexed-wide-candidate(links<[u16]:1,_>, input<[u8]>, position<u64>, query<u64>, distance<u64>, attempts<u64>, best<u64>) => (out<u64>) :=
  tail := bt-saturating-sub(best, 3u64)
  at := bits/wrapping-add(position, tail)
  visible := (tail != 0u64? | true => level6-indexed-current(links, at) != 0u64 | false => true)
  shift := bits/wrapping-sub(56u64, bits/shift-left-wrap(best, 3u64))
  mask := bits/shift-right-wrap(18446744073709551615u64, shift)
  out := (visible?
    | true => (best < 8u64?
      | true => level6-indexed-wide-prefix(links, input, position, query, mask, distance, attempts)
      | false => level6-indexed-wide-ending(links, input, position, query, tail, prefix-readable(input, at), distance, attempts))
    | false => 0u64).

// The lead and ending words overlap when the previous floor is
// between eight and eleven, proving every byte through that floor.
level6-indexed-wide-refine(input<[u8]>, position<u64>, prior<u64>, maximum<u64>, prefix<u64>, best<u64>) => (out<u64>) :=
  exact := prefix != 0u64 && prefix < 8u64
  matched := ((best >= 8u64 && best <= 11u64)? | true => bits/wrapping-add(best, 1u64) | false => 8u64)
  out := (exact? | true => prefix | false => extend-length(input, position, prior, matched, maximum)).

level6-indexed-wide-walk(links<[u16]:1,_>, input<[u8]>, position<u64>, query<u64>, distance<u64>, attempts<u64>, result<u64>, maximum<u64>, nice<u64>) => (out<u64>) :=
  best := bits/shift-right-wrap(result, 16u64)
  found := level6-indexed-wide-candidate(links, input, position, query, distance, attempts, best)
  chosen := bits/and(found, 65535u64)
  remaining := bits/and(bits/shift-right-wrap(found, 16u64), 255u64)
  prefix := bits/shift-right-wrap(found, 24u64)
  prior := bits/wrapping-sub(position, chosen)
  width := (chosen != 0u64? | true => level6-indexed-wide-refine(input, position, prior, maximum, prefix, best) | false => best)
  improved := width > best
  match := (improved? | true => bits/or(bits/shift-left-wrap(width, 16u64), chosen) | false => result)
  out := (remaining <= 1u64?
    | true => match
    | false => (bits/shift-right-wrap(match, 16u64) >= nice?
      | true => match
      | false => (level6-indexed-next(links, prior, chosen)?
        | 0u64 => match
        | next => level6-indexed-wide-walk(links, input, position, query, next, bits/wrapping-sub(remaining, 1u64), match, maximum, nice)))).

level6-indexed-wide-probe(links<[u16]:1,_>, input<[u8]>, position<u64>, distance<u64>, attempts<u64>, floor<u64>, maximum<u64>) => (out<level6-match>) :=
  nice := bt-minimum(maximum, 65u64)
  found := (floor < nice?
    | true => level6-indexed-wide-walk(links, input, position, word-readable(input, position), distance, attempts, bits/shift-left-wrap(floor, 16u64), maximum, nice)
    | false => bits/shift-left-wrap(floor, 16u64))
  out := {length: bits/shift-right-wrap(found, 16u64), distance: bits/and(found, 65535u64)}.

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    source = args.origin.read_text()
    before = source.index("level6-indexed-probe(links<")
    call = "    | true => level6-indexed-search(links, input, position, prefix-readable(input, position), distance, attempts, floor, 0u64, maximum, bt-minimum(maximum, 65u64))"
    section = source[before:]
    assert section.count(call) == 1
    section = section.replace(call, """    | true => (maximum >= 8u64?
      | true => level6-indexed-wide-probe(links, input, position, distance, attempts, floor, maximum)
      | false => level6-indexed-search(links, input, position, prefix-readable(input, position), distance, attempts, floor, 0u64, maximum, bt-minimum(maximum, 65u64)))""")
    args.destination.write_text(source[:before] + WIDE + section)


if __name__ == "__main__":
    main()
