"""Keep the complete reference hash identity in a smaller head table."""

from argparse import ArgumentParser
from pathlib import Path


LOOKUP = """// Each head holds the original sixteen-bit hash above its position.
// There are no removals and fewer live positions than head slots, so an
// empty slot proves absence and a collision can continue in the table.
<level6-compact-head> := <{slot<u64> older<u64>}>

level6-compact-find-head(history<[u32]:1,@COUNT@>, bucket<u64>, cursor<u64>) => (out<level6-compact-head>) :=
  index := bits/and(cursor, @MASK@u64)
  slot := bits/wrapping-add(index, 1u64)
  word := bt-word32(history[slot])
  ordinal := bits/and(word, 65535u64)
  found := ordinal == 0u64 || bits/shift-right-wrap(word, 16u64) == bucket
  out := (found?
    | true => {slot: slot, older: ordinal}
    | false => level6-compact-find-head(history, bucket, index + 1u64)).

level6-compact-insert(history<[u32]:1,@COUNT@>, bucket<u64>, slot<u64>, position<u64>, head<u64>) => (out<[u32]:1,@COUNT@>) :=
  ordinal := bits/wrapping-add(position, 1u64)
  packed := bits/or(bits/shift-left-wrap(bucket, 16u64), ordinal)
  ~updated := history
  updated[slot] = bt-narrow32(packed)
  updated[bits/wrapping-add(@CAPACITY@u64, ordinal)] = bt-narrow32(head)
  out := updated.

level6-compact-index-word(history<[u32]:1,@COUNT@>, position<u64>, key<u32>) => (out<[u32]:1,@COUNT@>) :=
  bucket := lz-hash(key, 16u64)
  head := level6-compact-find-head(history, bucket, bucket)
  out := level6-compact-insert(history, bucket, head.slot, position, head.older).

"""


def once(source,old,new):
    assert source.count(old)==1,old
    return source.replace(old,new)


def main():
    cli=ArgumentParser(__doc__)
    cli.add_argument('origin',type=Path)
    cli.add_argument('destination',type=Path)
    cli.add_argument('--larger',action='store_true')
    args=cli.parse_args()
    source=args.origin.read_text()
    begin=source.index('// One contiguous input below 10,000 bytes')
    stop=source.index('level6-reference-compress-mixed(input<',begin)
    medium=source[begin:stop]
    capacity=16384 if args.larger else 8192
    count=capacity+10000+320
    helper=(LOOKUP.replace('@COUNT@',str(count)).replace('@MASK@',str(capacity-1)).replace('@CAPACITY@',str(capacity)))
    a=medium.index('// Heads use the original 16-bit hash.')
    b=medium.index('level6-medium-index-four(history<',a)
    medium=medium[:a]+helper+medium[b:]
    medium=medium.replace('[u16]:1,75856',f'[u32]:1,{count}').replace('level6-medium-','level6-compact-')
    medium=medium.replace('level6-compress-medium(', 'level6-compress-compact-medium(')
    medium=medium.replace('75537u64',f'{capacity+10001}u64').replace('65536u64',f'{capacity}u64')
    medium=medium.replace('bt-word16(history[','bt-word32(history[').replace('bt-word16(heads[','bt-word32(heads[')
    medium=once(medium,'updated[slot] = bt-narrow16(bits/wrapping-add(count, 1u64))',
                'updated[slot] = bt-narrow32(bits/wrapping-add(count, 1u64))')
    medium=once(medium,'0u16 | i <- 0u64..=75855u64',f'0u32 | i <- 0u64..={count-1}u64')
    medium=once(medium,
       '''  bucket := bits/wrapping-add(level6-reference-bucket(bt-narrow32(query), position), 1u64)
  head := history[bucket]
  node := bt-word16(head)''',
       '''  bucket := level6-reference-bucket(bt-narrow32(query), position)
  head := level6-compact-find-head(history, bucket, bucket)
  node := head.older''')
    medium=once(medium,'level6-compact-insert(history, bucket, position, head)',
                       'level6-compact-insert(history, bucket, head.slot, position, node)')
    source=source[:begin]+medium+source[stop:]
    previous='      | true => level6-compress-medium(input, output, length)'
    if args.larger:
        new='      | true => level6-compress-compact-medium(input, output, length)'
    else:
        new='''      | true => (length <= 8192u64?
        | true => level6-compress-compact-medium(input, output, length)
        | false => level6-reference-compress(input, output))'''
    destination=args.destination
    destination.write_text(once(source,previous,new))


if __name__=='__main__':
    main()
