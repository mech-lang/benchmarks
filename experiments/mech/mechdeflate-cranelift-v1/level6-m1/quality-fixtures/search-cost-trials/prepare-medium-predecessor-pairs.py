"""Keep two exact predecessors in each bucket and each ring entry."""

from pathlib import Path
import sys


FIND = """// A bucket or saved link contains two consecutive ordinals. A rejected
// pair spends two attempts and continues with the second ordinal's link.
level6-medium-eligible-prefix(history<[u32]:1,75856>, input<[u8]>, query<u64>, required<u64>, group<u64>, attempts<u64>) => (out<u64>) :=
  first := bits/and(group, 65535u64)
  second := bits/shift-right-wrap(group, 16u64)
  delta := bits/xor(query, word-readable(input, bits/wrapping-sub(first, 1u64)))
  a := bits/and(delta, required) == 0u64
  second-live := !a && second != 0u64 && attempts > 1u64
  other := (second-live? | true => bits/xor(query, word-readable(input, bits/wrapping-sub(second, 1u64))) | false => 0u64)
  b := second-live && bits/and(other, required) == 0u64
  walk := second-live && !b && attempts > 2u64
  next := (walk? | true => bt-word32(history[bits/wrapping-add(65536u64, second)]) | false => 0u64)
  out := (a?
    | true => level6-medium-prefix-record(delta, first, attempts)
    | false => (b?
      | true => level6-medium-prefix-record(other, second, attempts - 1u64)
      | false => (next != 0u64?
        | true => level6-medium-eligible-prefix(history, input, query, required, next, attempts - 2u64)
        | false => 0u64))).

level6-medium-pair-ending(input<[u8]>, query<u64>, tail<u64>, ending<u32>, node<u64>) => (out<bool>) :=
  prior := bits/wrapping-sub(node, 1u64)
  adjacent := prefix-readable(input, bits/wrapping-add(prior, tail)) == ending
  out := (adjacent? | true => word-readable(input, prior) == query | false => false).

level6-medium-eligible-ending(history<[u32]:1,75856>, input<[u8]>, query<u64>, tail<u64>, ending<u32>, group<u64>, attempts<u64>) => (out<u64>) :=
  first := bits/and(group, 65535u64)
  second := bits/shift-right-wrap(group, 16u64)
  a := level6-medium-pair-ending(input, query, tail, ending, first)
  second-live := !a && second != 0u64 && attempts > 1u64
  b := (second-live? | true => level6-medium-pair-ending(input, query, tail, ending, second) | false => false)
  walk := second-live && !b && attempts > 2u64
  next := (walk? | true => bt-word32(history[bits/wrapping-add(65536u64, second)]) | false => 0u64)
  out := (a?
    | true => level6-reference-found(first, attempts)
    | false => (b?
      | true => level6-reference-found(second, attempts - 1u64)
      | false => (next != 0u64?
        | true => level6-medium-eligible-ending(history, input, query, tail, ending, next, attempts - 2u64)
        | false => 0u64))).

"""


def replace_once(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)


def main():
    origin,destination=map(Path,sys.argv[1:])
    source=origin.read_text()
    cut=source.index('// One contiguous input below 10,000 bytes')
    medium=source[cut:].replace('[u16]:1,75856','[u32]:1,75856')
    medium=replace_once(medium,'position<u64>, head<u16>)','position<u64>, head<u32>)')
    medium=replace_once(medium,'  updated[bucket] = bt-narrow16(ordinal)',
                        '''  packed := bits/or(bits/shift-left-wrap(bt-word32(head), 16u64), ordinal)
  updated[bucket] = bt-narrow32(packed)''')
    medium=replace_once(medium,'  count := bt-word16(history[slot])','  count := bt-word32(history[slot])')
    medium=replace_once(medium,'updated[slot] = bt-narrow16','updated[slot] = bt-narrow32')
    medium=replace_once(medium,'0u16 | i <- 0u64..=75855u64','0u32 | i <- 0u64..=75855u64')

    begin=medium.index('level6-medium-eligible-prefix(history<')
    end=medium.index('level6-medium-wide-candidate(history<',begin)
    medium=medium[:begin]+FIND+medium[end:]
    head=medium.index('level6-medium-wide-candidate(history<')
    bound=medium.index('level6-medium-probe-position(history<',head)
    before,walk,after=medium[:head],medium[head:bound],medium[bound:]
    before=replace_once(before,
        'true => bt-word16(history[bits/wrapping-add(65536u64, node)])',
        'true => bits/and(bt-word32(history[bits/wrapping-add(65536u64, node)]), 65535u64)')
    walk=walk.replace('node','group').replace('bt-word16(history','bt-word32(history')
    after=replace_once(after,'  node := bt-word16(head)',
                       '  group := bt-word32(head)\n  node := bits/and(group, 65535u64)')
    after=replace_once(after,'query, maximum, nice, node, attempts, floor, 0u64)\n',
                            'query, maximum, nice, group, attempts, floor, 0u64)\n')
    begin=after.index('level6-medium-load-tallies(heads<')
    end=after.index('level6-medium-pack-tallies(heads<',begin)
    after=after[:begin]+after[begin:end].replace('bt-word16(heads','bt-word32(heads')+after[end:]
    destination.write_text(source[:cut]+before+walk+after)


if __name__=='__main__':
    main()
