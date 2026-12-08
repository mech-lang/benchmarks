"""Use a narrower candidate set with three-, five-, and eight-byte keys."""

from argparse import ArgumentParser
from pathlib import Path


UPDATE = """level6-recent-short-slot(word<u64>) => (out<u64>) :=
  out := bits/wrapping-add(level6-recent-hash(bits/and(word, 16777215u64)), 1u64).

level6-recent-middle-slot(word<u64>) => (out<u64>) :=
  out := bits/wrapping-add(level6-recent-hash(bits/and(word, 1099511627775u64)), 16385u64).

level6-recent-long-slot(word<u64>) => (out<u64>) :=
  out := bits/wrapping-add(level6-recent-hash(word), 32769u64).

level6-recent-update(history<[u64]:1,49472>, position<u64>, word<u64>, available<u64>) => (out<[u64]:1,49472>) :=
  short := level6-recent-short-slot(word)
  middle := level6-recent-middle-slot(word)
  long := level6-recent-long-slot(word)
  ordinal := bits/wrapping-add(position, 1u64)
  use-middle := available >= 5u64
  use-long := available >= 8u64
  ~updated := history
  updated[short] = ordinal
  updated[middle] = (use-middle? | true => bits/or(bits/and(bits/shift-left-wrap(updated[middle], 16u64), 281474976710655u64), ordinal) | false => updated[middle])
  updated[long] = (use-long? | true => ordinal | false => updated[long])
  out := updated.

level6-recent-first-three(input<[u8]>, position<u64>) => (out<u64>) :=
  first := byte-readable(input, position)
  second := bits/shift-left-wrap(byte-readable(input, position + 1u64), 8u64)
  third := bits/shift-left-wrap(byte-readable(input, position + 2u64), 16u64)
  out := bits/or(bits/or(first, second), third).

level6-recent-short-query(input<[u8]>, position<u64>, available<u64>) => (out<u64>) :=
  near := (available >= 4u64? | true => bt-word32(prefix-readable(input, position)) | false => level6-recent-first-three(input, position))
  fifth := (available >= 5u64? | true => byte-readable(input, position + 4u64) | false => 0u64)
  out := bits/or(near, bits/shift-left-wrap(fifth, 32u64)).

level6-recent-query(input<[u8]>, position<u64>, available<u64>) => (out<u64>) :=
  out := (available >= 8u64? | true => word-readable(input, position) | false => level6-recent-short-query(input, position, available)).

"""

PROBE = """level6-recent-candidate(input<[u8]>, position<u64>, key<u64>, maximum<u64>, ordinal<u64>, covered<u64>, delta<u64>, best<u64>) => (out<u64>) :=
  prior := bits/wrapping-sub(ordinal, 1u64)
  live := ordinal != 0u64 && ordinal <= position
  length := (live? | true => level6-recent-match-length(input, position, prior, key, maximum) | false => 0u64)
  better := (@BOUND@?
    | true => level6-recent-price(input, position, prior, length, covered, delta)
    | false => 0u64)
  out := (better > best? | true => better | false => best).

level6-recent-pack-scan(input<[u8]>, position<u64>, key<u64>, maximum<u64>, group<u64>, covered<u64>, delta<u64>, best<u64>, previous<u64>) => (out<u64>) :=
  ordinal := bits/and(group, 65535u64)
  more := ordinal != 0u64 && ordinal != previous
  found := (more? | true => level6-recent-candidate(input, position, key, maximum, ordinal, covered, delta, best) | false => best)
  next := bits/shift-right-wrap(group, 16u64)
  out := (next != 0u64? | true => level6-recent-pack-scan(input, position, key, maximum, next, covered, delta, found, previous) | false => found).

level6-recent-probe-ready(history<[u64]:1,49472>, input<[u8]>, position<u64>, covered<u64>, maximum<u64>, delta<u64>) => (out<level6-recent-probe>) :=
  key := level6-recent-query(input, position, maximum)
  short := history[level6-recent-short-slot(key)]
  middle := (maximum >= 5u64? | true => history[level6-recent-middle-slot(key)] | false => 0u64)
  long := (maximum >= 8u64? | true => history[level6-recent-long-slot(key)] | false => 0u64)
  first := level6-recent-candidate(input, position, key, maximum, short, covered, delta, 0u64)
  second := level6-recent-pack-scan(input, position, key, maximum, middle, covered, delta, first, short)
  repeat := long == short || long == bits/and(middle, 65535u64) || long == bits/and(bits/shift-right-wrap(middle, 16u64), 65535u64) || long == bits/shift-right-wrap(middle, 32u64)
  best := (repeat? | true => second | false => level6-recent-candidate(input, position, key, maximum, long, covered, delta, second))
  updated := level6-recent-update(history, position, key, maximum)
  out := {history: updated, match: best}.

"""


def once(data,old,new):
    assert data.count(old)==1,old
    return data.replace(old,new)


def main():
    cli=ArgumentParser(__doc__)
    cli.add_argument('origin',type=Path)
    cli.add_argument('destination',type=Path)
    cli.add_argument('--bound',action='store_true')
    args=cli.parse_args()
    source=args.origin.read_text()
    before=source.index('// Four ordinals share one word.')
    end=source.index('// The two 32-bit price lanes',before)
    body=source[before:end].replace('[u64]:1,12608','[u64]:1,49472').replace('12607u64','49471u64')
    body=body[body.index('<level6-recent-probe>'):]
    body='// The five-byte bucket holds three recent ordinals in one word.\n'+body
    body=once(body,'11400714819323198485u64), 52u64)', '11400714819323198485u64), 50u64)')
    start=body.index('level6-recent-update(history<')
    stop=body.index('level6-recent-refill(history<',start)
    body=body[:start]+UPDATE+body[stop:]
    body=once(body,'''  more := position < stop && available >= 4u64
  wide := available >= 8u64
  out := (more?
    | true => level6-recent-refill(level6-recent-update(history, position, level6-recent-query(input, position, wide), wide),''',
        '''  more := position < stop && available >= 3u64
  out := (more?
    | true => level6-recent-refill(level6-recent-update(history, position, level6-recent-query(input, position, available), available),''')
    body=body.replace('12289u64','49153u64')
    body=once(body,'''  other := level6-recent-query(input, prior, wide)
  delta := bits/xor(query, other)
  prefix := bits/and(delta, 4294967295u64) == 0u64
  start := (wide? | true => 8u64 | false => 4u64)''',
        '''  other := (wide? | true => word-readable(input, prior) | false => (maximum >= 4u64? | true => bt-word32(prefix-readable(input, prior)) | false => level6-recent-first-three(input, prior)))
  start := (wide? | true => 8u64 | false => (maximum >= 4u64? | true => 4u64 | false => 3u64))
  reduced := (wide? | true => query | false => (maximum >= 4u64? | true => bits/and(query, 4294967295u64) | false => bits/and(query, 16777215u64)))
  delta := bits/xor(reduced, other)
  prefix := bits/and(delta, 16777215u64) == 0u64''')
    body=once(body,'  gain := bt-saturating-sub(bits/wrapping-add(base, 1u64), penalty)',
                    '  gain := bt-saturating-sub(base + width, penalty + 1u64)')
    start=body.index('level6-recent-candidate(input<')
    stop=body.index('level6-recent-probe-at(history<',start)
    bound='length >= 3u64'
    if args.bound:
        bound+=' && length * 6u64 + 3u64 >= bits/shift-right-wrap(best, 25u64)'
    body=body[:start]+PROBE.replace('@BOUND@',bound)+body[stop:]
    body=body.replace('end - position >= 4u64','end - position >= 3u64')
    tail=source[end:].replace('[u64]:1,12608','[u64]:1,49472').replace('12289u64','49153u64')
    args.destination.write_text(source[:before]+body+tail)


if __name__=='__main__':
    main()
