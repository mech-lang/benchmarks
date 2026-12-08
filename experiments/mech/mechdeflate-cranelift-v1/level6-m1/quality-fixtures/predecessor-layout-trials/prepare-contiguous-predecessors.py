"""Pre-index the medium parser's exact search order into contiguous spans."""

from argparse import ArgumentParser
from pathlib import Path
import re


INDEX = """// The first 65,536 cells hold bucket counts and then their write cursors.
// The next 10,000 cells store each position's hash and then its cursor.
// The active bucket list comes next, followed by the contiguous entries
// and the 320 tallies. Each bucket's entries start after a zero sentinel.
level6-medium-index-bucket(mixed<u64>, position<u64>) => (out<u64>) :=
  bucket := bits/wrapping-add(bits/shift-right-wrap(mixed, 16u64), 1u64)
  out := (position == 0u64? | true => 1u64 | false => bucket).

level6-medium-list-bucket(history<[u64]:1,105856>, count<u64>, bucket<u64>) => (out<[u64]:1,105856>) :=
  ~listed := history
  listed[bits/wrapping-add(75537u64, count)] = bucket
  out := listed.

<level6-medium-counted-buckets> := <{history<[u64]:1,105856> active<u64>}>

level6-medium-count-one(history<[u64]:1,105856>, position<u64>, active<u64>, mixed<u64>, bucket<u64>, count<u64>, fresh<bool>) => (out<[u64]:1,105856>) :=
  ~counted := history
  counted[bucket] = bits/wrapping-add(count, 1u64)
  counted[bits/wrapping-add(65537u64, position)] = mixed
  out := (fresh? | true => level6-medium-list-bucket(counted, active, bucket) | false => counted).

level6-medium-count-buckets(history<[u64]:1,105856>, input<[u8]>, position<u64>, stop<u64>, active<u64>) => (out<level6-medium-counted-buckets>) :=
  more := position < stop
  mixed := (more? | true => level6-mix-key(prefix-readable(input, position)) | false => 0u64)
  bucket := level6-medium-index-bucket(mixed, position)
  count := history[bucket]
  fresh := count == 0u64
  next := (fresh? | true => bits/wrapping-add(active, 1u64) | false => active)
  out := (more?
    | true => level6-medium-count-buckets(level6-medium-count-one(history, position, active, mixed, bucket, count, fresh), input, bits/wrapping-add(position, 1u64), stop, next)
    | false => {history: history, active: active}).

level6-medium-place-bucket(history<[u64]:1,105856>, bucket<u64>, cursor<u64>) => (out<[u64]:1,105856>) :=
  ~placed := history
  placed[bucket] = cursor
  out := placed.

level6-medium-place-buckets(history<[u64]:1,105856>, index<u64>, active<u64>, cursor<u64>) => (out<[u64]:1,105856>) :=
  live := index < active
  bucket := (live? | true => history[bits/wrapping-add(75537u64, index)] | false => 1u64)
  count := history[bucket]
  next := bits/wrapping-add(bits/wrapping-add(cursor, count), 1u64)
  out := (live?
    | true => level6-medium-place-buckets(level6-medium-place-bucket(history, bucket, cursor), bits/wrapping-add(index, 1u64), active, next)
    | false => history).

level6-medium-sorted-entry(history<[u64]:1,105856>, cursor<u64>) => (out<u64>) :=
  out := history[bits/wrapping-add(85536u64, cursor)].

// An odd multiplier permutes U32. The original bucket and low half
// prove equality of the first four bytes. The seeded position zero
// is eligible only when its actual hash also belongs to bucket zero.
level6-medium-cache-entry(input<[u8]>, position<u64>, end<u64>, mixed<u64>, bucket<u64>) => (out<u64>) :=
  readable := end - position >= 8u64
  tail := (readable? | true => bt-word32(prefix-readable(input, bits/wrapping-add(position, 4u64))) | false => 0u64)
  fingerprint := bits/shift-left-wrap(bits/and(mixed, 65535u64), 16u64)
  natural := bits/wrapping-add(bits/shift-right-wrap(mixed, 16u64), 1u64) == bucket
  tagged := (natural? | true => 16384u64 | false => 0u64)
  ordinal := bits/wrapping-add(position, 1u64)
  out := bits/or(bits/or(bits/shift-left-wrap(tail, 32u64), fingerprint), bits/or(tagged, ordinal)).

level6-medium-scatter-one(history<[u64]:1,105856>, input<[u8]>, position<u64>, end<u64>) => (out<[u64]:1,105856>) :=
  slot := bits/wrapping-add(65537u64, position)
  mixed := history[slot]
  bucket := level6-medium-index-bucket(mixed, position)
  cursor := history[bucket]
  entry := level6-medium-cache-entry(input, position, end, mixed, bucket)
  ~scattered := history
  scattered[bits/wrapping-add(85536u64, cursor)] = entry
  scattered[bucket] = bits/wrapping-add(cursor, 1u64)
  scattered[slot] = bits/wrapping-sub(cursor, 1u64)
  out := scattered.

level6-medium-scatter(history<[u64]:1,105856>, input<[u8]>, position<u64>, stop<u64>, end<u64>) => (out<[u64]:1,105856>) :=
  out := (position < stop?
    | true => level6-medium-scatter(level6-medium-scatter-one(history, input, position, end), input, bits/wrapping-add(position, 1u64), stop, end)
    | false => history).

level6-medium-empty-index() => (out<[u64]:1,105856>) :=
  out := [0u64 | index <- 0u64..=105855u64].

level6-medium-build-index(input<[u8]>, length<u64>) => (out<[u64]:1,105856>) :=
  empty := level6-medium-empty-index()
  stop := length - 4u64
  counted := level6-medium-count-buckets(empty, input, 0u64, stop, 0u64)
  laid-out := level6-medium-place-buckets(counted.history, 0u64, counted.active, 2u64)
  out := level6-medium-scatter(laid-out, input, 0u64, stop, length).

"""


SEARCH = """// The older entries are consecutive. The sentinel ends the bucket,
// and each nonzero entry spends one original search attempt.
level6-medium-linear-record(delta<u64>, cursor<u64>, attempts<u64>) => (out<u64>) :=
  suffix := bits/shift-right-wrap(delta, 32u64)
  width := (suffix == 0u64? | true => 8u64 | false => bits/wrapping-add(4u64, bits/shift-right-wrap(bits/trailing-zeros(suffix), 3u64)))
  out := bits/or(bits/shift-left-wrap(width, 24u64), level6-reference-found(cursor, attempts)).

level6-medium-linear-prefix(history<[u64]:1,105856>, query<u64>, mask<u64>, cursor<u64>, attempts<u64>) => (out<u64>) :=
  entry := level6-medium-sorted-entry(history, cursor)
  delta := bits/xor(entry, query)
  out := (bits/and(delta, mask) == 0u64?
    | true => level6-medium-linear-record(delta, cursor, attempts)
    | false => ((entry != 0u64 && attempts > 1u64)?
      | true => level6-medium-linear-prefix(history, query, mask, bits/wrapping-sub(cursor, 1u64), bits/wrapping-sub(attempts, 1u64))
      | false => 0u64)).

level6-medium-linear-ending(history<[u64]:1,105856>, input<[u8]>, query<u64>, tail<u64>, ending<u32>, cursor<u64>, attempts<u64>) => (out<u64>) :=
  entry := level6-medium-sorted-entry(history, cursor)
  prior := bits/wrapping-sub(bits/and(entry, 16383u64), 1u64)
  same := bits/and(bits/xor(entry, query), 18446744073709502464u64) == 0u64
  matched := (same? | true => prefix-readable(input, bits/wrapping-add(prior, tail)) == ending | false => false)
  out := (matched?
    | true => level6-reference-found(cursor, attempts)
    | false => ((entry != 0u64 && attempts > 1u64)?
      | true => level6-medium-linear-ending(history, input, query, tail, ending, bits/wrapping-sub(cursor, 1u64), bits/wrapping-sub(attempts, 1u64))
      | false => 0u64)).

level6-medium-linear-candidate(history<[u64]:1,105856>, input<[u8]>, position<u64>, query<u64>, cursor<u64>, attempts<u64>, best<u64>) => (out<u64>) :=
  longer := best >= 8u64
  prefix := bits/wrapping-add(best, 1u64) >= 4u64
  shift := bits/wrapping-sub(56u64, bits/shift-left-wrap(best, 3u64))
  suffix := (prefix? | true => bits/shift-right-wrap(18446744073709551615u64, shift) | false => 0u64)
  mask := bits/or(bits/and(suffix, 18446744069414584320u64), 4294918144u64)
  tail := bits/wrapping-sub(best, 3u64)
  out := (longer?
    | true => level6-medium-linear-ending(history, input, query, tail, prefix-readable(input, position + tail), cursor, attempts)
    | false => level6-medium-linear-prefix(history, query, mask, cursor, attempts)).

level6-medium-linear-match(history<[u64]:1,105856>, input<[u8]>, position<u64>, query<u64>, maximum<u64>, nice<u64>, cursor<u64>, attempts<u64>, best<u64>, distance<u64>) => (out<u64>) :=
  found := (best < nice? | true => level6-medium-linear-candidate(history, input, position, query, cursor, attempts, best) | false => 0u64)
  selected := bits/and(found, 65535u64)
  width := bits/shift-right-wrap(found, 24u64)
  remaining := bits/and(bits/shift-right-wrap(found, 16u64), 255u64)
  node := (selected != 0u64? | true => bits/and(level6-medium-sorted-entry(history, selected), 16383u64) | false => 0u64)
  prior := bits/wrapping-sub(node, 1u64)
  room := ((best >= 8u64 && best <= 11u64)? | true => best + 1u64 | false => 8u64)
  exact := width != 0u64 && width < 8u64
  extend := selected != 0u64 && !exact
  length := (exact? | true => width | false => (extend? | true => extend-length(input, position, prior, room, maximum) | false => best))
  improved := length > best
  result := (improved? | true => length | false => best)
  offset := (improved? | true => position - prior | false => distance)
  out := ((remaining > 1u64 && result < nice)?
    | true => level6-medium-linear-match(history, input, position, query, maximum, nice, bits/wrapping-sub(selected, 1u64), bits/wrapping-sub(remaining, 1u64), result, offset)
    | false => bits/or(bits/shift-left-wrap(result, 16u64), offset)).

level6-medium-linear-tail(history<[u64]:1,105856>, input<[u8]>, position<u64>, query<u32>, maximum<u64>, cursor<u64>, attempts<u64>, best<u64>, distance<u64>) => (out<u64>) :=
  entry := level6-medium-sorted-entry(history, cursor)
  prior := bits/wrapping-sub(bits/and(entry, 16383u64), 1u64)
  live := entry != 0u64 && best < maximum
  identical := (live? | true => prefix-readable(input, prior) == query | false => false)
  length := (identical? | true => extend-length(input, position, prior, 4u64, maximum) | false => best)
  better := length > best
  result := (better? | true => length | false => best)
  offset := (better? | true => position - prior | false => distance)
  out := ((live && attempts > 1u64 && result < maximum)?
    | true => level6-medium-linear-tail(history, input, position, query, maximum, bits/wrapping-sub(cursor, 1u64), bits/wrapping-sub(attempts, 1u64), result, offset)
    | false => bits/or(bits/shift-left-wrap(result, 16u64), offset)).

level6-medium-linear-word(word<u64>) => (out<u64>) :=
  prefix := bits/and(level6-mix-key(bt-narrow32(word)), 65535u64)
  out := bits/or(bits/and(word, 18446744069414584320u64), bits/or(bits/shift-left-wrap(prefix, 16u64), 16384u64)).

level6-medium-probe-position(history<[u64]:1,105856>, input<[u8]>, position<u64>, maximum<u64>, floor<u64>, attempts<u64>) => (out<level6-medium-probe>) :=
  cursor := history[bits/wrapping-add(65537u64, position)]
  nice := bt-minimum(maximum, 65u64)
  found := (maximum >= 8u64?
    | true => level6-medium-linear-match(history, input, position, level6-medium-linear-word(word-readable(input, position)), maximum, nice, cursor, attempts, floor, 0u64)
    | false => level6-medium-linear-tail(history, input, position, prefix-readable(input, position), maximum, cursor, attempts, floor, 0u64))
  out := {history: history, word: found}.

"""


COMPACT_SEARCH = """// A tag proves that all four hash bytes match the query. The zero
// sentinel and the artificial first bucket both fail this comparison.
level6-medium-linear-prefix(history<[u64]:1,105856>, tag<u64>, cursor<u64>, attempts<u64>) => (out<u64>) :=
  entry := level6-medium-sorted-entry(history, cursor)
  out := (bits/shift-right-wrap(entry, 14u64) == tag?
    | true => level6-reference-found(cursor, attempts)
    | false => ((entry != 0u64 && attempts > 1u64)?
      | true => level6-medium-linear-prefix(history, tag, bits/wrapping-sub(cursor, 1u64), bits/wrapping-sub(attempts, 1u64))
      | false => 0u64)).

level6-medium-linear-ending(history<[u64]:1,105856>, input<[u8]>, tag<u64>, tail<u64>, ending<u32>, cursor<u64>, attempts<u64>) => (out<u64>) :=
  entry := level6-medium-sorted-entry(history, cursor)
  prior := bits/wrapping-sub(bits/and(entry, 16383u64), 1u64)
  same := bits/shift-right-wrap(entry, 14u64) == tag
  matched := (same? | true => prefix-readable(input, bits/wrapping-add(prior, tail)) == ending | false => false)
  out := (matched?
    | true => level6-reference-found(cursor, attempts)
    | false => ((entry != 0u64 && attempts > 1u64)?
      | true => level6-medium-linear-ending(history, input, tag, tail, ending, bits/wrapping-sub(cursor, 1u64), bits/wrapping-sub(attempts, 1u64))
      | false => 0u64)).

level6-medium-linear-candidate(history<[u64]:1,105856>, input<[u8]>, position<u64>, tag<u64>, cursor<u64>, attempts<u64>, best<u64>) => (out<u64>) :=
  tail := bt-saturating-sub(best, 3u64)
  out := (tail != 0u64?
    | true => level6-medium-linear-ending(history, input, tag, tail, prefix-readable(input, bits/wrapping-add(position, tail)), cursor, attempts)
    | false => level6-medium-linear-prefix(history, tag, cursor, attempts)).

level6-medium-linear-match(history<[u64]:1,105856>, input<[u8]>, position<u64>, tag<u64>, maximum<u64>, nice<u64>, cursor<u64>, attempts<u64>, best<u64>, distance<u64>) => (out<u64>) :=
  found := (best < nice? | true => level6-medium-linear-candidate(history, input, position, tag, cursor, attempts, best) | false => 0u64)
  selected := bits/and(found, 65535u64)
  remaining := bits/shift-right-wrap(found, 16u64)
  node := (selected != 0u64? | true => bits/and(level6-medium-sorted-entry(history, selected), 16383u64) | false => 0u64)
  prior := bits/wrapping-sub(node, 1u64)
  room := ((best >= 4u64 && best <= 7u64)? | true => best + 1u64 | false => 4u64)
  length := (selected != 0u64? | true => extend-length(input, position, prior, room, maximum) | false => best)
  improved := length > best
  result := (improved? | true => length | false => best)
  offset := (improved? | true => position - prior | false => distance)
  out := ((remaining > 1u64 && result < nice)?
    | true => level6-medium-linear-match(history, input, position, tag, maximum, nice, bits/wrapping-sub(selected, 1u64), bits/wrapping-sub(remaining, 1u64), result, offset)
    | false => bits/or(bits/shift-left-wrap(result, 16u64), offset)).

level6-medium-probe-position(history<[u64]:1,105856>, input<[u8]>, position<u64>, maximum<u64>, floor<u64>, attempts<u64>) => (out<level6-medium-probe>) :=
  cursor := history[bits/wrapping-add(65537u64, position)]
  nice := bt-minimum(maximum, 65u64)
  prefix := bits/and(level6-mix-key(prefix-readable(input, position)), 65535u64)
  tag := bits/or(bits/shift-left-wrap(prefix, 2u64), 1u64)
  found := level6-medium-linear-match(history, input, position, tag, maximum, nice, cursor, attempts, floor, 0u64)
  out := {history: history, word: found}.

"""


def replace_once(text, old, new):
    assert text.count(old) == 1,old
    return text.replace(old,new)


def narrow_index(parser):
    parser=parser.replace('[u64]:1,105856','[u32]:1,105856')
    parser=replace_once(parser,'[0u64 | index <- 0u64..=105855u64]', '[0u32 | index <- 0u64..=105855u64]')
    parser=replace_once(parser,'''level6-medium-cache-entry(input<[u8]>, position<u64>, end<u64>, mixed<u64>, bucket<u64>) => (out<u64>) :=
  readable := end - position >= 8u64
  tail := (readable? | true => bt-word32(prefix-readable(input, bits/wrapping-add(position, 4u64))) | false => 0u64)''',
                        'level6-medium-cache-entry(position<u64>, mixed<u64>, bucket<u64>) => (out<u64>) :=')
    parser=replace_once(parser,'bits/or(bits/or(bits/shift-left-wrap(tail, 32u64), fingerprint), bits/or(tagged, ordinal))',
                        'bits/or(fingerprint, bits/or(tagged, ordinal))')
    parser=parser.replace('level6-medium-scatter-one(history<[u32]:1,105856>, input<[u8]>, position<u64>, end<u64>)',
                          'level6-medium-scatter-one(history<[u32]:1,105856>, position<u64>)')
    parser=replace_once(parser,'level6-medium-cache-entry(input, position, end, mixed, bucket)',
                        'level6-medium-cache-entry(position, mixed, bucket)')
    parser=parser.replace('level6-medium-scatter(history<[u32]:1,105856>, input<[u8]>, position<u64>, stop<u64>, end<u64>)',
                          'level6-medium-scatter(history<[u32]:1,105856>, position<u64>, stop<u64>)')
    parser=replace_once(parser,'level6-medium-scatter(level6-medium-scatter-one(history, input, position, end), input, bits/wrapping-add(position, 1u64), stop, end)',
                        'level6-medium-scatter(level6-medium-scatter-one(history, position), bits/wrapping-add(position, 1u64), stop)')
    parser=replace_once(parser,'level6-medium-scatter(laid-out, input, 0u64, stop, length)',
                        'level6-medium-scatter(laid-out, 0u64, stop)')
    parser,reads=re.subn(r'(?<!\w)((?:history|heads)\[[^\]]+\])',r'bt-word32(\1)',parser)
    parser,writes=re.subn(r'^(  \w+\[[^\]]+\] = )(.+)$',r'\1bt-narrow32(\2)',parser,flags=re.M)
    assert reads==12 and writes==8,(reads,writes)
    return parser


def main():
    cli=ArgumentParser(__doc__)
    cli.add_argument('origin',type=Path)
    cli.add_argument('destination',type=Path)
    cli.add_argument('--compact',action='store_true')
    args=cli.parse_args()
    source=args.origin.read_text()
    start=source.index('// One contiguous input below 10,000 bytes')
    stop=source.index('level6-reference-compress-mixed(input<',start)
    parser=source[start:stop].replace('[u16]:1,75856','[u64]:1,105856')
    a=parser.index('// Heads use the original 16-bit hash.')
    b=parser.index('level6-medium-increment(history<',a)
    parser=parser[:a]+INDEX+parser[b:]
    a=parser.index('// The query and its predecessor')
    b=parser.index('level6-medium-seek(history<',a)
    parser=parser[:a]+(COMPACT_SEARCH if args.compact else SEARCH)+parser[b:]
    parser=replace_once(parser,'''  stop := picked.position + length
  looked := length < bt-minimum(end - picked.position, 65u64)
  start := picked.position + (looked? | true => 2u64 | false => 1u64)
  indexed := ((more && end - stop >= 5u64)?
    | true => level6-medium-refill(picked.history, input, start, stop)
    | false => picked.history)''','''  stop := picked.position + length
  indexed := picked.history''')
    parser=replace_once(parser,'''level6-medium-empty-history() => (out<[u64]:1,105856>) :=
  out := [0u16 | i <- 0u64..=75855u64].

''','')
    parser=replace_once(parser,'  initial := level6-medium-empty-history()','  initial := level6-medium-build-index(input, length)')
    parser=replace_once(parser,'  count := bt-word16(history[slot])','  count := history[slot]')
    parser=replace_once(parser,'  updated[slot] = bt-narrow16(bits/wrapping-add(count, 1u64))','  updated[slot] = bits/wrapping-add(count, 1u64)')
    assert parser.count('75537u64')==4
    a=parser.index('level6-medium-increment(history<')
    parser=parser[:a]+parser[a:].replace('75537u64','105537u64')
    parser,count=re.subn(r'bt-word16\((heads\[[^\]]+\])\)',r'\1',parser)
    assert count==4
    if args.compact:
        parser=narrow_index(parser)
    args.destination.write_text(source[:start]+parser+source[stop:])


if __name__=='__main__':
    main()
