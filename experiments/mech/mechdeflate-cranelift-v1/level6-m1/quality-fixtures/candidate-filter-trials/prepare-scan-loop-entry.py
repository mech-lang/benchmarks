"""Use a single rejection edge and test the attempt budget on loop entry."""

from argparse import ArgumentParser
from pathlib import Path


LONG = """// The rejection edge performs one link read. The loop header checks
// both the window cutoff and the remaining search budget.
level6-reference-find-prefix(history<[u16]:1,98304>, input<[u8]>, base<u64>, cutoff<u64>, key<u32>, node<u64>, attempts<u64>) => (out<u64>) :=
  out := ((node <= cutoff || attempts == 0u64)?
    | true => 0u64
    | false => (level6-reference-equal-word(input, bits/wrapping-add(base, node), key)?
      | true => level6-reference-found(node, attempts)
      | false => level6-reference-find-prefix(history, input, base, cutoff, key, bt-word16(history[bits/wrapping-add(level6-chain-slot(node), 1u64)]), bits/wrapping-sub(attempts, 1u64)))).

level6-reference-suffix-match(input<[u8]>, base<u64>, tail-base<u64>, key<u32>, tail-key<u32>, node<u64>) => (out<bool>) :=
  out := (level6-reference-equal-word(input, bits/wrapping-add(tail-base, node), tail-key)?
    | true => level6-reference-equal-word(input, bits/wrapping-add(base, node), key)
    | false => false).

level6-reference-find-suffix(history<[u16]:1,98304>, input<[u8]>, base<u64>, tail-base<u64>, cutoff<u64>, key<u32>, tail-key<u32>, node<u64>, attempts<u64>) => (out<u64>) :=
  out := ((node <= cutoff || attempts == 0u64)?
    | true => 0u64
    | false => (level6-reference-suffix-match(input, base, tail-base, key, tail-key, node)?
      | true => level6-reference-found(node, attempts)
      | false => level6-reference-find-suffix(history, input, base, tail-base, cutoff, key, tail-key, bt-word16(history[bits/wrapping-add(level6-chain-slot(node), 1u64)]), bits/wrapping-sub(attempts, 1u64)))).

"""


MEDIUM = """level6-medium-loop-difference(input<[u8]>, query<u64>, node<u64>) => (out<u64>) :=
  out := bits/xor(query, word-readable(input, bits/wrapping-sub(node, 1u64))).

level6-medium-loop-prefix-match(difference<u64>, required<u64>, node<u64>, attempts<u64>) => (out<u64>) :=
  out := (bits/and(difference, required) == 0u64?
    | true => level6-medium-prefix-record(difference, node, attempts)
    | false => 0u64).

level6-medium-eligible-prefix(history<[u16]:1,75856>, input<[u8]>, query<u64>, required<u64>, node<u64>, attempts<u64>) => (out<u64>) :=
  out := ((node == 0u64 || attempts == 0u64)?
    | true => 0u64
    | false => (level6-medium-loop-prefix-match(level6-medium-loop-difference(input, query, node), required, node, attempts)?
      | 0u64 => level6-medium-eligible-prefix(history, input, query, required, bt-word16(history[bits/wrapping-add(65536u64, node)]), bits/wrapping-sub(attempts, 1u64))
      | found => found)).

level6-medium-loop-ending(input<[u8]>, query<u64>, tail<u64>, ending<u32>, node<u64>) => (out<bool>) :=
  prior := bits/wrapping-sub(node, 1u64)
  out := (prefix-readable(input, bits/wrapping-add(prior, tail)) == ending?
    | true => word-readable(input, prior) == query
    | false => false).

level6-medium-eligible-ending(history<[u16]:1,75856>, input<[u8]>, query<u64>, tail<u64>, ending<u32>, node<u64>, attempts<u64>) => (out<u64>) :=
  out := ((node == 0u64 || attempts == 0u64)?
    | true => 0u64
    | false => (level6-medium-loop-ending(input, query, tail, ending, node)?
      | true => bits/or(bits/shift-left-wrap(attempts, 16u64), node)
      | false => level6-medium-eligible-ending(history, input, query, tail, ending, bt-word16(history[bits/wrapping-add(65536u64, node)]), bits/wrapping-sub(attempts, 1u64)))).

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('origin', type=Path)
    cli.add_argument('destination', type=Path)
    cli.add_argument('--medium', action='store_true')
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index('level6-reference-find-prefix(history<')
    end = source.index('level6-reference-chain(history<',start)
    source = source[:start] + LONG + source[end:]
    if args.medium:
        start = source.index('level6-medium-eligible-prefix(history<')
        end = source.index('level6-medium-wide-candidate(history<',start)
        source = source[:start] + MEDIUM + source[end:]
    args.destination.write_text(source)


if __name__=='__main__':
    main()
