"""Walk the static predecessor table with one-based candidate addresses."""

from argparse import ArgumentParser
from pathlib import Path


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


PREVIOUS = """level6-indexed-previous(links<[u16]:1,_>, node<u64>, cutoff<u64>) => (out<u64>) :=
  gap := bt-word16(links[node])
  older := bits/wrapping-sub(node, gap)
  out := (gap != 0u64 && older > cutoff? | true => older | false => 0u64).

"""


BIASED_PREVIOUS = """// Zero represents a gap of one full window. Adding the encoded
// gap before removing that bias rejects both zero links and expired
// predecessors with the same lower bound comparison.
level6-indexed-previous(links<[u16]:1,_>, node<u64>, cutoff<u64>) => (out<u64>) :=
  gap := bt-word16(links[node])
  biased := bits/wrapping-add(node, gap)
  out := (biased > cutoff? | true => bits/wrapping-sub(biased, 32768u64) | false => 0u64).

"""


SEARCH = """level6-indexed-found(node<u64>, attempts<u64>) => (out<u64>) :=
  out := bits/or(bits/shift-left-wrap(attempts, 32u64), node).

level6-indexed-prefix(links<[u16]:1,_>, input<[u8]>, key<u32>, cutoff<u64>, node<u64>, attempts<u64>) => (out<u64>) :=
  prior := bits/wrapping-sub(node, 1u64)
  matched := prefix-readable(input, prior) == key
  next := ((!matched && attempts > 1u64)? | true => level6-indexed-previous(links, node, cutoff) | false => 0u64)
  out := (matched?
    | true => level6-indexed-found(node, attempts)
    | false => (next != 0u64?
      | true => level6-indexed-prefix(links, input, key, cutoff, next, bits/wrapping-sub(attempts, 1u64))
      | false => 0u64)).

level6-indexed-suffix(links<[u16]:1,_>, input<[u8]>, key<u32>, tail<u64>, tail-key<u32>, cutoff<u64>, node<u64>, attempts<u64>) => (out<u64>) :=
  prior := bits/wrapping-sub(node, 1u64)
  ending := prefix-readable(input, bits/wrapping-add(prior, tail)) == tail-key
  matched := (ending? | true => prefix-readable(input, prior) == key | false => false)
  next := ((!matched && attempts > 1u64)? | true => level6-indexed-previous(links, node, cutoff) | false => 0u64)
  out := (matched?
    | true => level6-indexed-found(node, attempts)
    | false => (next != 0u64?
      | true => level6-indexed-suffix(links, input, key, tail, tail-key, cutoff, next, bits/wrapping-sub(attempts, 1u64))
      | false => 0u64)).

level6-indexed-ending(links<[u16]:1,_>, input<[u8]>, position<u64>, key<u32>, tail<u64>, cutoff<u64>, node<u64>, attempts<u64>) => (out<u64>) :=
  at := bits/wrapping-add(position, tail)
  older := links[bits/wrapping-add(at, 1u64)]
  out := (older != 0u16?
    | true => level6-indexed-suffix(links, input, key, tail, prefix-readable(input, at), cutoff, node, attempts)
    | false => 0u64).

level6-indexed-search(links<[u16]:1,_>, input<[u8]>, position<u64>, key<u32>, cutoff<u64>, node<u64>, attempts<u64>, best<u64>, selected<u64>, maximum<u64>, nice<u64>) => (out<level6-match>) :=
  visit := node != 0u64 && best < nice
  tail := bt-saturating-sub(best, 3u64)
  found := (visit?
    | true => (tail != 0u64?
      | true => level6-indexed-ending(links, input, position, key, tail, cutoff, node, attempts)
      | false => level6-indexed-prefix(links, input, key, cutoff, node, attempts))
    | false => 0u64)
  candidate := bits/and(found, 4294967295u64)
  remaining := bits/shift-right-wrap(found, 32u64)
  prior := bits/wrapping-sub(candidate, 1u64)
  width := (remaining != 0u64? | true => extend-length(input, position, prior, 4u64, maximum) | false => best)
  improved := width > best
  result := (improved? | true => width | false => best)
  chosen := (improved? | true => candidate | false => selected)
  next := ((result < nice && remaining > 1u64)? | true => level6-indexed-previous(links, candidate, cutoff) | false => 0u64)
  distance := (chosen != 0u64? | true => bits/wrapping-sub(bits/wrapping-add(position, 1u64), chosen) | false => 0u64)
  out := (next != 0u64?
    | true => level6-indexed-search(links, input, position, key, cutoff, next, bits/wrapping-sub(remaining, 1u64), result, chosen, maximum, nice)
    | false => {length: result, distance: distance}).

level6-indexed-probe(links<[u16]:1,_>, input<[u8]>, position<u64>, input-length<u64>, floor<u64>, attempts<u64>) => (out<level6-match>) :=
  maximum := bt-minimum(input-length - position, 258u64)
  ordinal := bits/wrapping-add(position, 1u64)
  cutoff := @CUTOFF@
  node := (maximum >= 5u64? | true => level6-indexed-previous(links, ordinal, cutoff) | false => 0u64)
  out := (node != 0u64?
    | true => level6-indexed-search(links, input, position, prefix-readable(input, position), cutoff, node, attempts, floor, 0u64, maximum, bt-minimum(maximum, 65u64))
    | false => {length: floor, distance: 0u64}).

"""


def change_cursor(source, biased):
    begin = source.index("level6-indexed-current(links<")
    end = source.index("<level6-indexed-step> :=", begin)
    if biased:
        cutoff = "(ordinal < 32768u64? | true => 32768u64 | false => ordinal)"
        previous = BIASED_PREVIOUS
    else:
        cutoff = "bt-saturating-sub(ordinal, 32768u64)"
        previous = PREVIOUS
    source = source[:begin] + previous + SEARCH.replace("@CUTOFF@", cutoff) + source[end:]
    if biased:
        source = once(source, "  kept := (distance < 32768u64? | true => distance | false => 0u64)",
                      "  kept := (distance < 32768u64? | true => bits/wrapping-sub(32768u64, distance) | false => 0u64)")
    return source


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--biased", action="store_true")
    args = cli.parse_args()
    args.destination.write_text(change_cursor(args.origin.read_text(), args.biased))


if __name__ == "__main__":
    main()
