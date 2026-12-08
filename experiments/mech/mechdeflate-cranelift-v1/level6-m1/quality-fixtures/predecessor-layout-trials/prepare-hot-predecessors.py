"""Give frequently used medium-parser hash chains a contiguous recent window."""

from argparse import ArgumentParser
from pathlib import Path
import re


INDEX = """// The ordinary chain remains authoritative. A cached row holds up to
// 64 consecutive predecessors whose four-byte keys are identical. A
// key collision or a full row pool keeps the affected bucket on its chain.
<level6-medium-hot-update> := <{history<[u32]:1,84177> metadata<u64>}>
<level6-medium-hot-warmed> := <{history<[u32]:1,84177> complete<bool>}>

level6-medium-raw-link(history<[u32]:1,84177>, node<u64>) => (out<u64>) :=
  out<u64> := history[bits/wrapping-add(65536u64, node)].

level6-medium-hot-base(row<u64>) => (out<u64>) :=
  out := bits/wrapping-add(75537u64, bits/shift-left-wrap(bits/wrapping-sub(row, 1u64), 6u64)).

level6-medium-hot-entry(history<[u32]:1,84177>, base<u64>, cursor<u64>) => (out<u64>) :=
  out<u64> := history[bits/wrapping-add(base, cursor)].

level6-medium-hot-key(history<[u32]:1,84177>, row<u64>) => (out<u32>) :=
  out := history[bits/wrapping-add(83728u64, row)].

level6-medium-hot-cache(history<[u32]:1,84177>, input<[u8]>, position<u64>, ordinal<u64>, base<u64>, cursor<u64>) => (out<[u32]:1,84177>) :=
  fifth := byte-readable(input, bits/wrapping-add(position, 4u64))
  sixth := byte(input, bits/wrapping-add(position, 5u64))
  bytes := bits/or(bits/shift-left-wrap(fifth, 16u64), bits/shift-left-wrap(sixth, 24u64))
  ~cached := history
  cached[bits/wrapping-add(base, cursor)] = bt-narrow32(bits/or(bytes, ordinal))
  out := cached.

level6-medium-hot-warm(history<[u32]:1,84177>, input<[u8]>, key<u32>, node<u64>, base<u64>, cursor<u64>) => (out<level6-medium-hot-warmed>) :=
  position := bits/wrapping-sub(node, 1u64)
  same := (node != 0u64? | true => prefix-readable(input, position) == key | false => false)
  cached := (same? | true => level6-medium-hot-cache(history, input, position, node, base, cursor) | false => history)
  out := ((same && cursor != 0u64)?
    | true => level6-medium-hot-warm(cached, input, key, level6-medium-raw-link(cached, node), base, bits/wrapping-sub(cursor, 1u64))
    | false => {history: cached, complete: same}).

level6-medium-hot-open(history<[u32]:1,84177>, input<[u8]>, position<u64>, ordinal<u64>, key<u32>, prior<u64>) => (out<level6-medium-hot-update>) :=
  active<u64> := history[83857u64]
  room := active < 128u64
  row := bits/wrapping-add(active, 1u64)
  base := level6-medium-hot-base(row)
  warm := (room?
    | true => level6-medium-hot-warm(history, input, key, prior, base, @WARM@u64)
    | false => {history: history, complete: false})
  out := (warm.complete?
    | true => level6-medium-hot-activate(warm.history, input, position, ordinal, key, row, base)
    | false => {history: warm.history, metadata: @COLD@u64}).

level6-medium-hot-activate(history<[u32]:1,84177>, input<[u8]>, position<u64>, ordinal<u64>, key<u32>, row<u64>, base<u64>) => (out<level6-medium-hot-update>) :=
  ~updated := level6-medium-hot-cache(history, input, position, ordinal, base, @CURRENT@u64)
  updated[83857u64] = bt-narrow32(row)
  updated[bits/wrapping-add(83728u64, row)] = key
  out := {history: updated, metadata: bits/or(bits/shift-left-wrap(row, 22u64), @COLD@u64)}.

level6-medium-hot-advance(history<[u32]:1,84177>, input<[u8]>, position<u64>, ordinal<u64>, key<u32>, row<u64>, cursor<u64>) => (out<level6-medium-hot-update>) :=
  same := level6-medium-hot-key(history, row) == key
  cache := (same? | true => level6-medium-hot-cache(history, input, position, ordinal, level6-medium-hot-base(row), cursor) | false => history)
  next := bits/and(bits/wrapping-add(cursor, 1u64), 63u64)
  metadata := (same? | true => bits/or(bits/shift-left-wrap(row, 22u64), bits/shift-left-wrap(next, 16u64)) | false => @COLD@u64)
  out := {history: cache, metadata: metadata}.

level6-medium-insert(history<[u32]:1,84177>, input<[u8]>, bucket<u64>, position<u64>, key<u32>, head<u64>) => (out<[u32]:1,84177>) :=
  ordinal := bits/wrapping-add(position, 1u64)
  prior := bits/and(head, 65535u64)
  row := bits/shift-right-wrap(head, 22u64)
  cursor := bits/and(bits/shift-right-wrap(head, 16u64), 63u64)
  ~linked := history
  linked[bits/wrapping-add(65536u64, ordinal)] = bt-narrow32(prior)
  tracked := (row != 0u64?
    | true => level6-medium-hot-advance(linked, input, position, ordinal, key, row, cursor)
    | false => (cursor == @CURRENT@u64?
      | true => level6-medium-hot-open(linked, input, position, ordinal, key, prior)
      | false => {history: linked, metadata: bits/shift-left-wrap(bt-minimum(bits/wrapping-add(cursor, 1u64), @THRESHOLD@u64), 16u64)}))
  ~updated := tracked.history
  updated[bucket] = bt-narrow32(bits/or(tracked.metadata, ordinal))
  out := updated.

"""


SEARCH = """level6-medium-hot-record(entry<u64>, cursor<u64>, attempts<u64>, width<u64>) => (out<u64>) :=
  node := bits/and(entry, 65535u64)
  out := bits/or(bits/or(bits/shift-left-wrap(cursor, 32u64), bits/shift-left-wrap(width, 24u64)), level6-reference-found(node, attempts)).

level6-medium-hot-find-prefix(history<[u32]:1,84177>, base<u64>, cursor<u64>, wanted<u64>, mask<u64>, attempts<u64>) => (out<u64>) :=
  entry := level6-medium-hot-entry(history, base, cursor)
  delta := bits/xor(bits/shift-right-wrap(entry, 16u64), wanted)
  live := entry != 0u64
  matched := live && bits/and(delta, mask) == 0u64
  width := (delta == 0u64? | true => 6u64 | false => (bits/and(delta, 255u64) == 0u64? | true => 5u64 | false => 4u64))
  out := (matched?
    | true => level6-medium-hot-record(entry, cursor, attempts, width)
    | false => ((live && attempts > 1u64)?
      | true => level6-medium-hot-find-prefix(history, base, bits/and(bits/wrapping-sub(cursor, 1u64), 63u64), wanted, mask, bits/wrapping-sub(attempts, 1u64))
      | false => 0u64)).

level6-medium-hot-find-ending(history<[u32]:1,84177>, input<[u8]>, base<u64>, cursor<u64>, wanted<u64>, tail<u64>, ending<u32>, attempts<u64>) => (out<u64>) :=
  entry := level6-medium-hot-entry(history, base, cursor)
  live := entry != 0u64
  start := bits/wrapping-add(bits/wrapping-sub(bits/and(entry, 65535u64), 1u64), tail)
  prefix := live && bits/shift-right-wrap(entry, 16u64) == wanted
  matched := (prefix? | true => prefix-readable(input, start) == ending | false => false)
  out := (matched?
    | true => level6-medium-hot-record(entry, cursor, attempts, 0u64)
    | false => ((live && attempts > 1u64)?
      | true => level6-medium-hot-find-ending(history, input, base, bits/and(bits/wrapping-sub(cursor, 1u64), 63u64), wanted, tail, ending, bits/wrapping-sub(attempts, 1u64))
      | false => 0u64)).

level6-medium-hot-find(history<[u32]:1,84177>, input<[u8]>, position<u64>, base<u64>, cursor<u64>, wanted<u64>, best<u64>, attempts<u64>) => (out<u64>) :=
  mask := (best < 4u64? | true => 0u64 | false => (best == 4u64? | true => 255u64 | false => 65535u64))
  tail := bits/wrapping-sub(best, 3u64)
  out := (best >= 6u64?
    | true => level6-medium-hot-find-ending(history, input, base, cursor, wanted, tail, prefix-readable(input, position + tail), attempts)
    | false => level6-medium-hot-find-prefix(history, base, cursor, wanted, mask, attempts)).

level6-medium-hot-walk(history<[u32]:1,84177>, input<[u8]>, position<u64>, wanted<u64>, maximum<u64>, nice<u64>, base<u64>, cursor<u64>, attempts<u64>, best<u64>, distance<u64>) => (out<u64>) :=
  found := (best < nice? | true => level6-medium-hot-find(history, input, position, base, cursor, wanted, best, attempts) | false => 0u64)
  ordinal := bits/and(found, 65535u64)
  prior := bits/wrapping-sub(ordinal, 1u64)
  width := bits/and(bits/shift-right-wrap(found, 24u64), 255u64)
  exact := width != 0u64 && width < 6u64
  start := ((best >= 6u64 && best <= 9u64)? | true => best + 1u64 | false => 6u64)
  length := (exact? | true => width | false => (ordinal != 0u64? | true => extend-length(input, position, prior, start, maximum) | false => best))
  better := length > best
  result := (better? | true => length | false => best)
  offset := (better? | true => position - prior | false => distance)
  remaining := bits/and(bits/shift-right-wrap(found, 16u64), 255u64)
  older := bits/and(bits/wrapping-sub(bits/shift-right-wrap(found, 32u64), 1u64), 63u64)
  out := ((remaining > 1u64 && result < nice)?
    | true => level6-medium-hot-walk(history, input, position, wanted, maximum, nice, base, older, bits/wrapping-sub(remaining, 1u64), result, offset)
    | false => bits/or(bits/shift-left-wrap(result, 16u64), offset)).

"""


def replace_once(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)


def main():
    cli=ArgumentParser(__doc__)
    cli.add_argument('origin',type=Path)
    cli.add_argument('destination',type=Path)
    cli.add_argument('--threshold',choices=(8,12,16,24),type=int,default=16)
    args=cli.parse_args()
    source=args.origin.read_text()
    start=source.index('// One contiguous input below 10,000 bytes')
    stop=source.index('level6-reference-compress-mixed(input<',start)
    medium=source[start:stop].replace('[u16]:1,75856','[u32]:1,84177')
    a=medium.index('level6-medium-insert(history<')
    b=medium.index('level6-medium-index-word(history<',a)
    index=INDEX.replace('@THRESHOLD@',str(args.threshold)).replace('@CURRENT@',str(args.threshold-1))
    index=index.replace('@WARM@',str(args.threshold-2)).replace('@COLD@',str(args.threshold<<16))
    medium=medium[:a]+index+medium[b:]
    medium=replace_once(medium,'level6-medium-index-word(history<[u32]:1,84177>, position<u64>, key<u32>)',
                        'level6-medium-index-word(history<[u32]:1,84177>, input<[u8]>, position<u64>, key<u32>)')
    medium=replace_once(medium,'level6-medium-insert(history, bucket, position, history[bucket])',
                        'level6-medium-insert(history, input, bucket, position, key, bt-word32(history[bucket]))')
    medium=replace_once(medium,'level6-medium-index-four(history<[u32]:1,84177>, position<u64>, word<u64>)',
                        'level6-medium-index-four(history<[u32]:1,84177>, input<[u8]>, position<u64>, word<u64>)')
    medium=medium.replace('level6-medium-index-word(history, position,','level6-medium-index-word(history, input, position,')
    for preceding in ('first','second','third'):
        medium=replace_once(medium,f'level6-medium-index-word({preceding}, position',f'level6-medium-index-word({preceding}, input, position')
    medium=replace_once(medium,'level6-medium-index-four(history, position, word-readable','level6-medium-index-four(history, input, position, word-readable')
    for name,count in [('node',3),('ordinal',1)]:
        old=f'bt-word16(history[bits/wrapping-add(65536u64, {name})])'
        assert medium.count(old)==count
        medium=medium.replace(old,f'level6-medium-raw-link(history, {name})')
    medium=replace_once(medium,'level6-medium-probe-position(history<',SEARCH+'level6-medium-probe-position(history<')
    medium=replace_once(medium,'''  bucket := bits/wrapping-add(level6-reference-bucket(bt-narrow32(query), position), 1u64)
  head := history[bucket]
  node := bt-word16(head)''','''  key := bt-narrow32(query)
  bucket := bits/wrapping-add(level6-reference-bucket(key, position), 1u64)
  head := bt-word32(history[bucket])
  node := bits/and(head, 65535u64)
  row := bits/shift-right-wrap(head, 22u64)
  other := (row != 0u64 && maximum >= 8u64? | true => level6-medium-hot-key(history, row) == key | false => false)
  cursor := bits/and(bits/wrapping-sub(bits/shift-right-wrap(head, 16u64), 1u64), 63u64)
  wanted := bits/and(bits/shift-right-wrap(query, 32u64), 65535u64)''')
    medium=replace_once(medium,'''  match := (maximum >= 8u64?
    | true => level6-medium-wide-walk(history, input, position, query, maximum, nice, node, attempts, floor, 0u64)
    | false => level6-medium-walk(history, input, position, query, maximum, nice, node, attempts, floor, 0u64, 0u64, 0u32))
  out := {history: level6-medium-insert(history, bucket, position, head), word: match}.''','''  match := (other?
    | true => level6-medium-hot-walk(history, input, position, wanted, maximum, nice, level6-medium-hot-base(row), cursor, attempts, floor, 0u64)
    | false => (maximum >= 8u64?
      | true => level6-medium-wide-walk(history, input, position, query, maximum, nice, node, attempts, floor, 0u64)
      | false => level6-medium-walk(history, input, position, query, maximum, nice, node, attempts, floor, 0u64, 0u64, 0u32)))
  out := {history: level6-medium-insert(history, input, bucket, position, key, head), word: match}.''')
    assert medium.count('75537u64')==3
    a=medium.index('level6-medium-increment(history<')
    medium=medium[:a]+medium[a:].replace('75537u64','83858u64')
    medium=replace_once(medium,'  count := bt-word16(history[slot])','  count := bt-word32(history[slot])')
    medium=replace_once(medium,'updated[slot] = bt-narrow16','updated[slot] = bt-narrow32')
    medium=replace_once(medium,'0u16 | i <- 0u64..=75855u64','0u32 | i <- 0u64..=84176u64')
    medium,count=re.subn(r'bt-word16\((heads\[[^\]]+\])\)',r'bt-word32(\1)',medium)
    assert count==4
    args.destination.write_text(source[:start]+medium+source[stop:])


if __name__=='__main__':
    main()
