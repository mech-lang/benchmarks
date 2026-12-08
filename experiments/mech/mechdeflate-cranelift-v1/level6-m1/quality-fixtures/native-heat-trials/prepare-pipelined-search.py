"""Overlap two ordinary predecessor tests while preserving search order."""

from argparse import ArgumentParser
from pathlib import Path


LONG = """// The first link is independent of the first input comparison.
// A pair uses the original chain and consumes one attempt per node.
level6-reference-pair-link(history<[u16]:1,98304>, node<u64>) => (out<u64>) :=
  out<u64> := history[bits/wrapping-add(level6-chain-slot(node), 1u64)].

level6-reference-pair-ending(input<[u8]>, base<u64>, tail-base<u64>, key<u32>, tail-key<u32>, node<u64>) => (out<bool>) :=
  out := (level6-reference-equal-word(input, bits/wrapping-add(tail-base, node), tail-key)?
    | true => level6-reference-equal-word(input, bits/wrapping-add(base, node), key)
    | false => false).

level6-reference-find-prefix(history<[u16]:1,98304>, input<[u8]>, base<u64>, cutoff<u64>, key<u32>, node<u64>, attempts<u64>) => (out<u64>) :=
  second := level6-reference-pair-link(history, node)
  live := second > cutoff && attempts > 1u64
  first-match := level6-reference-equal-word(input, bits/wrapping-add(base, node), key)
  second-match := (live? | true => level6-reference-equal-word(input, bits/wrapping-add(base, second), key) | false => false)
  walk := live && !first-match && !second-match && attempts > 2u64
  next := (walk? | true => level6-reference-pair-link(history, second) | false => 0u64)
  out := (first-match?
    | true => level6-reference-found(node, attempts)
    | false => (second-match?
      | true => level6-reference-found(second, bits/wrapping-sub(attempts, 1u64))
      | false => (next > cutoff?
        | true => level6-reference-find-prefix(history, input, base, cutoff, key, next, bits/wrapping-sub(attempts, 2u64))
        | false => 0u64))).

level6-reference-find-suffix(history<[u16]:1,98304>, input<[u8]>, base<u64>, tail-base<u64>, cutoff<u64>, key<u32>, tail-key<u32>, node<u64>, attempts<u64>) => (out<u64>) :=
  second := level6-reference-pair-link(history, node)
  live := second > cutoff && attempts > 1u64
  first-match := level6-reference-pair-ending(input, base, tail-base, key, tail-key, node)
  second-match := (live? | true => level6-reference-pair-ending(input, base, tail-base, key, tail-key, second) | false => false)
  walk := live && !first-match && !second-match && attempts > 2u64
  next := (walk? | true => level6-reference-pair-link(history, second) | false => 0u64)
  out := (first-match?
    | true => level6-reference-found(node, attempts)
    | false => (second-match?
      | true => level6-reference-found(second, bits/wrapping-sub(attempts, 1u64))
      | false => (next > cutoff?
        | true => level6-reference-find-suffix(history, input, base, tail-base, cutoff, key, tail-key, next, bits/wrapping-sub(attempts, 2u64))
        | false => 0u64))).

"""


MEDIUM = """level6-medium-pair-link(history<[u16]:1,75856>, node<u64>) => (out<u64>) :=
  out<u64> := history[bits/wrapping-add(65536u64, node)].

level6-medium-pair-difference(input<[u8]>, query<u64>, node<u64>) => (out<u64>) :=
  out := bits/xor(query, word-readable(input, bits/wrapping-sub(node, 1u64))).

level6-medium-pair-ending(input<[u8]>, query<u64>, tail<u64>, ending<u32>, node<u64>) => (out<bool>) :=
  previous := bits/wrapping-sub(node, 1u64)
  out := (prefix-readable(input, bits/wrapping-add(previous, tail)) == ending?
    | true => word-readable(input, previous) == query
    | false => false).

level6-medium-eligible-prefix(history<[u16]:1,75856>, input<[u8]>, query<u64>, required<u64>, node<u64>, attempts<u64>) => (out<u64>) :=
  second := level6-medium-pair-link(history, node)
  live := second != 0u64 && attempts > 1u64
  difference := level6-medium-pair-difference(input, query, node)
  other := (live? | true => level6-medium-pair-difference(input, query, second) | false => 0u64)
  first-match := bits/and(difference, required) == 0u64
  second-match := live && bits/and(other, required) == 0u64
  walk := live && !first-match && !second-match && attempts > 2u64
  next := (walk? | true => level6-medium-pair-link(history, second) | false => 0u64)
  out := (first-match?
    | true => level6-medium-prefix-record(difference, node, attempts)
    | false => (second-match?
      | true => level6-medium-prefix-record(other, second, bits/wrapping-sub(attempts, 1u64))
      | false => (next != 0u64?
        | true => level6-medium-eligible-prefix(history, input, query, required, next, bits/wrapping-sub(attempts, 2u64))
        | false => 0u64))).

level6-medium-eligible-ending(history<[u16]:1,75856>, input<[u8]>, query<u64>, tail<u64>, ending<u32>, node<u64>, attempts<u64>) => (out<u64>) :=
  second := level6-medium-pair-link(history, node)
  live := second != 0u64 && attempts > 1u64
  first-match := level6-medium-pair-ending(input, query, tail, ending, node)
  second-match := (live? | true => level6-medium-pair-ending(input, query, tail, ending, second) | false => false)
  walk := live && !first-match && !second-match && attempts > 2u64
  next := (walk? | true => level6-medium-pair-link(history, second) | false => 0u64)
  out := (first-match?
    | true => level6-reference-found(node, attempts)
    | false => (second-match?
      | true => level6-reference-found(second, bits/wrapping-sub(attempts, 1u64))
      | false => (next != 0u64?
        | true => level6-medium-eligible-ending(history, input, query, tail, ending, next, bits/wrapping-sub(attempts, 2u64))
        | false => 0u64))).

"""


def splice(source, beginning, end, body):
    start = source.index(beginning)
    return source[:start] + body + source[source.index(end, start):]


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('origin', type=Path)
    cli.add_argument('destination', type=Path)
    cli.add_argument('--medium', action='store_true')
    args = cli.parse_args()
    source = args.origin.read_text()
    source = splice(source, 'level6-reference-find-prefix(history<', 'level6-reference-chain(history<', LONG)
    if args.medium:
        source = splice(source, 'level6-medium-eligible-prefix(history<', 'level6-medium-wide-candidate(history<', MEDIUM)
    args.destination.write_text(source)


if __name__ == '__main__':
    main()
