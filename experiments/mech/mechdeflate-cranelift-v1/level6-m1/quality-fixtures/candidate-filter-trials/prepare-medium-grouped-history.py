"""Group exact hash-chain predecessors by a bit of their fifth byte."""

from argparse import ArgumentParser
from pathlib import Path
import re


INDEX = """// Each head holds the fifth-byte groups, the unfiltered head, and
// the original bucket rank. Its previous value is the new node's link.
// A group jump can therefore spend exactly as many attempts as the chain.
level6-medium-fifth-lane(word<u64>) => (out<u64>) :=
  fifth := bits/shift-right-wrap(word, 32u64)
  out := bits/shift-left-wrap(bits/and(@FIFTH@, 1u64), 4u64).

level6-medium-head-lane(head<u64>, lane<u64>) => (out<u64>) :=
  out := bits/and(bits/shift-right-wrap(head, lane), 65535u64).

level6-medium-insert(history<[u64]:1,75856>, bucket<u64>, position<u64>, head<u64>, lane<u64>) => (out<[u64]:1,75856>) :=
  ordinal := bits/wrapping-add(position, 1u64)
  rank := bits/wrapping-add(bits/shift-right-wrap(head, 48u64), 1u64)
  retained := bits/xor(4294967295u64, bits/shift-left-wrap(65535u64, lane))
  older-group := bits/and(head, retained)
  groups := bits/or(older-group, bits/shift-left-wrap(ordinal, lane))
  updated-head := bits/or(bits/shift-left-wrap(rank, 48u64), bits/or(bits/shift-left-wrap(ordinal, 32u64), groups))
  ~updated := history
  updated[bucket] = updated-head
  updated[bits/wrapping-add(65536u64, ordinal)] = head
  out := updated.

level6-medium-index-word(history<[u64]:1,75856>, position<u64>, word<u64>) => (out<[u64]:1,75856>) :=
  bucket := bits/wrapping-add(lz-hash(bt-narrow32(word), 16u64), 1u64)
  out := level6-medium-insert(history, bucket, position, history[bucket], level6-medium-fifth-lane(word)).

level6-medium-five-readable(input<[u8]>, position<u64>) => (out<u64>) :=
  prefix := bt-word32(prefix-readable(input, position))
  byte := byte-readable(input, bits/wrapping-add(position, 4u64))
  out := bits/or(prefix, bits/shift-left-wrap(byte, 32u64)).

level6-medium-index-four(history<[u64]:1,75856>, position<u64>, word<u64>) => (out<[u64]:1,75856>) :=
  first := level6-medium-index-word(history, position, word)
  second := level6-medium-index-word(first, position + 1u64, bits/shift-right-wrap(word, 8u64))
  third := level6-medium-index-word(second, position + 2u64, bits/shift-right-wrap(word, 16u64))
  out := level6-medium-index-word(third, position + 3u64, bits/shift-right-wrap(word, 24u64)).

"""


SEARCH = """// The stored rank is the rank immediately before the candidate.
// Checking it against the lower bound also caps grouped jumps.
level6-medium-grouped-link(history<[u64]:1,75856>, node<u64>) => (out<u64>) :=
  out := history[bits/wrapping-add(65536u64, node)].

level6-medium-prefix-record(difference<u64>, node<u64>) => (out<u64>) :=
  width := bits/shift-right-wrap(bits/trailing-zeros(difference), 3u64)
  out := bits/or(bits/shift-left-wrap(width, 16u64), node).

level6-medium-eligible-prefix(history<[u64]:1,75856>, input<[u8]>, query<u64>, required<u64>, node<u64>, lane<u64>, lower<u64>) => (out<u64>) :=
  older := level6-medium-grouped-link(history, node)
  live := bits/shift-right-wrap(older, 48u64) >= lower
  prior := bits/wrapping-sub(node, 1u64)
  difference := (live? | true => bits/xor(query, word-readable(input, prior)) | false => 0u64)
  matched := live && bits/and(difference, required) == 0u64
  next := level6-medium-head-lane(older, lane)
  out := (matched?
    | true => level6-medium-prefix-record(difference, node)
    | false => ((live && next != 0u64)?
      | true => level6-medium-eligible-prefix(history, input, query, required, next, lane, lower)
      | false => 0u64)).

level6-medium-eligible-ending(history<[u64]:1,75856>, input<[u8]>, query<u64>, tail<u64>, ending<u32>, node<u64>, lane<u64>, lower<u64>) => (out<u64>) :=
  older := level6-medium-grouped-link(history, node)
  live := bits/shift-right-wrap(older, 48u64) >= lower
  prior := bits/wrapping-sub(node, 1u64)
  near := (live? | true => prefix-readable(input, bits/wrapping-add(prior, tail)) == ending | false => false)
  matched := (near? | true => word-readable(input, prior) == query | false => false)
  next := level6-medium-head-lane(older, lane)
  out := (matched?
    | true => node
    | false => ((live && next != 0u64)?
      | true => level6-medium-eligible-ending(history, input, query, tail, ending, next, lane, lower)
      | false => 0u64)).

level6-medium-wide-candidate(history<[u64]:1,75856>, input<[u8]>, position<u64>, query<u64>, node<u64>, lane<u64>, lower<u64>, best<u64>) => (out<u64>) :=
  longer := best >= 8u64
  mask-shift := bits/wrapping-sub(56u64, bits/shift-left-wrap(best, 3u64))
  required := bits/shift-right-wrap(18446744073709551615u64, mask-shift)
  tail := bits/wrapping-sub(best, 3u64)
  out := (longer?
    | true => level6-medium-eligible-ending(history, input, query, tail, prefix-readable(input, position + tail), node, lane, lower)
    | false => level6-medium-eligible-prefix(history, input, query, required, node, lane, lower)).

level6-medium-wide-walk(history<[u64]:1,75856>, input<[u8]>, position<u64>, query<u64>, maximum<u64>, nice<u64>, head<u64>, lane<u64>, lower<u64>, best<u64>, distance<u64>) => (out<u64>) :=
  chosen-lane := (best >= 4u64? | true => lane | false => 32u64)
  node := level6-medium-head-lane(head, chosen-lane)
  visiting := node != 0u64 && bits/shift-right-wrap(head, 48u64) > lower && best < nice
  found := (visiting? | true => level6-medium-wide-candidate(history, input, position, query, node, chosen-lane, lower, best) | false => 0u64)
  ordinal := bits/and(found, 65535u64)
  interim := bits/shift-right-wrap(found, 16u64)
  prior := bits/wrapping-sub(ordinal, 1u64)
  exact := interim != 0u64 && interim < 8u64
  room := ((best >= 8u64 && best <= 11u64)? | true => best + 1u64 | false => 8u64)
  extending := ordinal != 0u64 && !exact
  length := (exact? | true => interim | false => (extending? | true => extend-length(input, position, prior, room, maximum) | false => best))
  improved := length > best
  result := (improved? | true => length | false => best)
  offset := (improved? | true => bits/wrapping-sub(position, prior) | false => distance)
  out := ((ordinal != 0u64 && result < nice)?
    | true => level6-medium-wide-walk(history, input, position, query, maximum, nice, level6-medium-grouped-link(history, ordinal), lane, lower, result, offset)
    | false => bits/or(bits/shift-left-wrap(result, 16u64), offset)).

level6-medium-probe-position(history<[u64]:1,75856>, input<[u8]>, position<u64>, maximum<u64>, floor<u64>, attempts<u64>) => (out<level6-medium-probe>) :=
  word := (maximum >= 8u64? | true => word-readable(input, position) | false => level6-medium-five-readable(input, position))
  bucket := bits/wrapping-add(level6-reference-bucket(bt-narrow32(word), position), 1u64)
  head := history[bucket]
  lane := level6-medium-fifth-lane(word)
  node := level6-medium-head-lane(head, 32u64)
  lower := bt-saturating-sub(bits/shift-right-wrap(head, 48u64), attempts)
  nice := bt-minimum(maximum, 65u64)
  match := (maximum >= 8u64?
    | true => level6-medium-wide-walk(history, input, position, word, maximum, nice, head, lane, lower, floor, 0u64)
    | false => level6-medium-walk(history, input, position, bt-word32(bt-narrow32(word)), maximum, nice, node, attempts, floor, 0u64, 0u64, 0u32))
  out := {history: level6-medium-insert(history, bucket, position, head, lane), word: match}.

"""


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('origin', type=Path)
    cli.add_argument('destination', type=Path)
    cli.add_argument('--fold-fifth', action='store_true')
    cli.add_argument('--three-groups', action='store_true')
    args = cli.parse_args()
    source = args.origin.read_text()
    cut = source.index('// One contiguous input below 10,000 bytes')
    medium = source[cut:].replace('[u16]:1,75856', '[u64]:1,75856')
    begin = medium.index('// Heads use the original 16-bit hash.')
    end = medium.index('level6-medium-refill(history<', begin)
    fifth = 'bits/xor(fifth, bits/shift-right-wrap(fifth, 2u64))' if args.fold_fifth else 'fifth'
    index = INDEX.replace('@FIFTH@', fifth)
    if args.three_groups:
        head = index.index('  out := bits/shift-left-wrap(bits/and(')
        stop = index.index('\n\n', head)
        index = index[:head] + '''  group := bits/and(fifth, 3u64)
  out := ((group == 0u64)? | true => 0u64 | false => (group == 1u64? | true => 14u64 | false => 28u64)).''' + index[stop:]
        start = index.index('  out := bits/and(bits/shift-right-wrap(head, lane),')
        stop = index.index('\n\n', start)
        index = index[:start] + '''  selected := (lane == 32u64? | true => bits/shift-right-wrap(head, 56u64) | false => lane)
  out := bits/and(bits/shift-right-wrap(head, selected), 16383u64).''' + index[stop:]
        start = index.index('  rank := bits/wrapping-add(')
        stop = index.index('\n  ~updated', start)
        index = index[:start] + '''  previous-rank := bits/and(bits/shift-right-wrap(head, 42u64), 16383u64)
  rank := bits/wrapping-add(previous-rank, 1u64)
  retained := bits/xor(4398046511103u64, bits/shift-left-wrap(16383u64, lane))
  groups := bits/or(bits/and(head, retained), bits/shift-left-wrap(ordinal, lane))
  updated-head := bits/or(bits/shift-left-wrap(lane, 56u64), bits/or(bits/shift-left-wrap(rank, 42u64), groups))''' + index[stop:]
    medium = medium[:begin] + index + medium[end:]
    medium = once(medium, 'position, prefix-readable(input, position))', 'position, level6-medium-five-readable(input, position))')
    medium = once(medium, '  count := bt-word16(history[slot])', '  count := history[slot]')
    medium = once(medium, 'updated[slot] = bt-narrow16(bits/wrapping-add(count, 1u64))', 'updated[slot] = bits/wrapping-add(count, 1u64)')
    medium = once(medium, '0u16 | i <- 0u64..=75855u64', '0u64 | i <- 0u64..=75855u64')
    begin = medium.index('// A failed predecessor leaves the match floor unchanged.')
    end = medium.index('level6-medium-seek(history<', begin)
    search = SEARCH
    if args.three_groups:
        for name in ('head', 'older'):
            search = search.replace(f'bits/shift-right-wrap({name}, 48u64)',
                                    f'bits/and(bits/shift-right-wrap({name}, 42u64), 16383u64)')
    medium = medium[:begin] + search + medium[end:]
    medium = once(medium, 'bt-word16(history[bits/wrapping-add(65536u64, node)])',
                  'level6-medium-head-lane(level6-medium-grouped-link(history, node), 32u64)')
    medium, count = re.subn(r'bt-word16\((heads\[[^\]]+\])\)', r'\1', medium)
    assert count == 4
    args.destination.write_text(source[:cut] + medium)


if __name__ == '__main__':
    main()
