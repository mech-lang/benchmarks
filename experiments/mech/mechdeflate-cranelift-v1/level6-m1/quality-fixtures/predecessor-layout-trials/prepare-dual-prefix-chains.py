"""Try shorter independent four-byte and six-byte match chains."""

from argparse import ArgumentParser
from pathlib import Path
import re


INDEX = """// The low and high halves of each head address independent hashes.
// Each indexed position retains the previous head from both chains.
level6-medium-six-bucket(word<u64>) => (out<u64>) :=
  key := bits/and(word, 281474976710655u64)
  product := bits/wrapping-mul(key, 11400714819323198485u64)
  out := bits/wrapping-add(bits/shift-right-wrap(product, 48u64), 1u64).

level6-medium-six-readable(input<[u8]>, position<u64>) => (out<u64>) :=
  prefix := bt-word32(prefix-readable(input, position))
  fifth := byte-readable(input, bits/wrapping-add(position, 4u64))
  sixth := byte(input, bits/wrapping-add(position, 5u64))
  out := bits/or(prefix, bits/or(bits/shift-left-wrap(fifth, 32u64), bits/shift-left-wrap(sixth, 40u64))).

level6-medium-dual-insert(history<[u32]:1,75856>, position<u64>, four<u64>, six<u64>, short-head<u64>, long-head<u64>) => (out<[u32]:1,75856>) :=
  ordinal := bits/wrapping-add(position, 1u64)
  upper := bits/shift-left-wrap(ordinal, 16u64)
  first := bits/or(bits/and(short-head, 4294901760u64), ordinal)
  low := (four == six? | true => ordinal | false => bits/and(long-head, 65535u64))
  second := bits/or(low, upper)
  previous := bits/or(bits/and(short-head, 65535u64), bits/and(long-head, 4294901760u64))
  ~updated := history
  updated[four] = bt-narrow32(first)
  updated[six] = bt-narrow32(second)
  updated[bits/wrapping-add(65536u64, ordinal)] = bt-narrow32(previous)
  out := updated.

level6-medium-index-word(history<[u32]:1,75856>, position<u64>, word<u64>) => (out<[u32]:1,75856>) :=
  four := bits/wrapping-add(level6-reference-bucket(bt-narrow32(word), position), 1u64)
  six := level6-medium-six-bucket(word)
  out := level6-medium-dual-insert(history, position, four, six, bt-word32(history[four]), bt-word32(history[six])).

level6-medium-index-three(history<[u32]:1,75856>, position<u64>, word<u64>) => (out<[u32]:1,75856>) :=
  first := level6-medium-index-word(history, position, word)
  second := level6-medium-index-word(first, position + 1u64, bits/shift-right-wrap(word, 8u64))
  out := level6-medium-index-word(second, position + 2u64, bits/shift-right-wrap(word, 16u64)).

"""


SEARCH = """level6-medium-dual-width(input<[u8]>, position<u64>, prior<u64>, query<u64>, maximum<u64>, minimum<u64>) => (out<u64>) :=
  mismatch := bits/xor(query, word-readable(input, prior))
  equal := (mismatch != 0u64? | true => bits/shift-right-wrap(bits/trailing-zeros(mismatch), 3u64) | false => 8u64)
  extend := equal == 8u64
  length := (extend? | true => extend-length(input, position, prior, 8u64, maximum) | false => equal)
  out := (length >= minimum? | true => length | false => 0u64).

level6-medium-dual-walk(history<[u32]:1,75856>, input<[u8]>, position<u64>, query<u64>, maximum<u64>, nice<u64>, packed<u64>, node<u64>, attempts<u64>, minimum<u64>, lane<u64>) => (out<u64>) :=
  best := bits/shift-right-wrap(packed, 16u64)
  distance := bits/and(packed, 65535u64)
  visit := node != 0u64 && best < nice
  prior := bits/wrapping-sub(node, 1u64)
  length := (visit? | true => level6-medium-dual-width(input, position, prior, query, maximum, minimum) | false => best)
  next-distance := bits/wrapping-sub(position, prior)
  nearer := length == best && distance != 0u64 && next-distance < distance && length >= minimum
  better := visit && (length > best || nearer)
  result := (better? | true => length | false => best)
  offset := (better? | true => next-distance | false => distance)
  found := bits/or(bits/shift-left-wrap(result, 16u64), offset)
  walk := visit && attempts > 1u64 && result < nice
  links := (walk? | true => bt-word32(history[bits/wrapping-add(65536u64, node)]) | false => 0u64)
  next := bits/and(bits/shift-right-wrap(links, lane), 65535u64)
  out := (next != 0u64?
    | true => level6-medium-dual-walk(history, input, position, query, maximum, nice, found, next, bits/wrapping-sub(attempts, 1u64), minimum, lane)
    | false => found).

level6-medium-dual-probe(history<[u32]:1,75856>, input<[u8]>, position<u64>, query<u64>, maximum<u64>, nice<u64>, short<u64>, long<u64>, floor<u64>, attempts<u64>) => (out<u64>) :=
  eager := attempts == 35u64
  initial := (eager? | true => @SHORT@u64 | false => @LAZY@u64)
  budget := (eager? | true => 16u64 | false => 8u64)
  pending := bits/shift-left-wrap(floor, 16u64)
  short-match := (floor < 5u64?
    | true => level6-medium-dual-walk(history, input, position, query, maximum, nice, pending, short, initial, 4u64, 0u64)
    | false => pending)
  out := level6-medium-dual-walk(history, input, position, query, maximum, nice, short-match, long, budget, 6u64, 16u64).

level6-medium-probe-position(history<[u32]:1,75856>, input<[u8]>, position<u64>, maximum<u64>, floor<u64>, attempts<u64>) => (out<level6-medium-probe>) :=
  wide := maximum >= 8u64
  query := (wide? | true => word-readable(input, position) | false => level6-medium-six-readable(input, position))
  four := bits/wrapping-add(level6-reference-bucket(bt-narrow32(query), position), 1u64)
  six := level6-medium-six-bucket(query)
  short-head := bt-word32(history[four])
  long-head := bt-word32(history[six])
  short := bits/and(short-head, 65535u64)
  long := bits/shift-right-wrap(long-head, 16u64)
  nice := bt-minimum(maximum, 65u64)
  match := (wide?
    | true => level6-medium-dual-probe(history, input, position, query, maximum, nice, short, long, floor, attempts)
    | false => level6-medium-walk(history, input, position, bt-word32(bt-narrow32(query)), maximum, nice, short, attempts, floor, 0u64, 0u64, 0u32))
  out := {history: level6-medium-dual-insert(history, position, four, six, short-head, long-head), word: match}.

"""


def replace_once(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)


def main():
    cli=ArgumentParser(__doc__)
    cli.add_argument('origin',type=Path)
    cli.add_argument('destination',type=Path)
    cli.add_argument('--short-depth',type=int,choices=(4,8),required=True)
    args=cli.parse_args()
    source=args.origin.read_text()
    start=source.index('// One contiguous input below 10,000 bytes')
    stop=source.index('level6-reference-compress-mixed(input<',start)
    medium=source[start:stop].replace('[u16]:1,75856','[u32]:1,75856')
    a=medium.index('// Heads use the original 16-bit hash.')
    b=medium.index('level6-medium-refill(history<',a)
    medium=medium[:a]+INDEX+medium[b:]
    medium=replace_once(medium,'  four := more && stop - position >= 4u64','  three := more && stop - position >= 3u64')
    medium=replace_once(medium,'    | true => level6-medium-index-four(history','    | true => level6-medium-index-three(history')
    medium=replace_once(medium,'  next := (four?','  next := (three?')
    medium=replace_once(medium,'(four? | true => 4u64','(three? | true => 3u64')
    medium=replace_once(medium,'position, prefix-readable(input, position))','position, level6-medium-six-readable(input, position))')
    a=medium.index('// A failed predecessor leaves the match floor unchanged.')
    b=medium.index('level6-medium-seek(history<',a)
    search=SEARCH.replace('@SHORT@',str(args.short_depth)).replace('@LAZY@',str(args.short_depth//2))
    medium=medium[:a]+search+medium[b:]
    medium=replace_once(medium,'bt-word16(history[bits/wrapping-add(65536u64, node)])',
                        'bits/and(bt-word32(history[bits/wrapping-add(65536u64, node)]), 65535u64)')
    medium=replace_once(medium,'  count := bt-word16(history[slot])','  count := bt-word32(history[slot])')
    medium=replace_once(medium,'updated[slot] = bt-narrow16','updated[slot] = bt-narrow32')
    medium=replace_once(medium,'0u16 | i <- 0u64..=75855u64','0u32 | i <- 0u64..=75855u64')
    medium,count=re.subn(r'bt-word16\((heads\[[^\]]+\])\)',r'bt-word32(\1)',medium)
    assert count==4
    args.destination.write_text(source[:start]+medium+source[stop:])


if __name__=='__main__':
    main()
