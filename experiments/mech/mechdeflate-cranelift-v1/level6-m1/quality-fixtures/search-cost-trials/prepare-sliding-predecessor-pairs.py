"""Retain two consecutive exact search nodes per packed entry."""

from argparse import ArgumentParser
from pathlib import Path
import re


HEADER = """<level6-cache-search-result> := <{history<@ROW@> length<u64> distance<u64>}>
<level6-cache-parse-step> := <{history<@ROW@> tokens<[u64]> frequencies<[u32]> observations<u64> position<u64>}>
<level6-cache-parsed-block> := <{history<@ROW@> tokens<[u64]> frequencies<[u32]> position<u64>}>

level6-cache-zero-history() => (out<@ROW@>) :=
  out := [0@CELL@ | i <- 0u64..=98303u64].

level6-cache-node(position<u64>) => (out<u64>) :=
  out := @ORDINAL@.

level6-cache-load-link(history<@ROW@>, ordinal<u64>) => (out<u64>) :=
  index := level6-chain-slot(@RING_ORDINAL@)
  out<u64> := history[bits/wrapping-add(index, 1u64)].

level6-cache-insert(history<@ROW@>, position<u64>, bucket<u64>, previous<@CELL@>) => (out<@ROW@>) :=
  ordinal := level6-cache-node(position)
  first<u64> := previous
  word := bits/or(ordinal, bits/shift-left-wrap(first, @WIDTH@u64))
  ~indexed := history
  indexed[bits/wrapping-add(bucket, 1u64)] = @NARROW@
  indexed[bits/wrapping-add(level6-chain-slot(position), 1u64)] = previous
  out := indexed.

level6-cache-index(history<@ROW@>, input<[u8]>, position<u64>) => (out<@ROW@>) :=
  current := @WINDOW@
  bucket := level6-reference-bucket(prefix-readable(input, position), position)
  prior := current[bits/wrapping-add(bucket, 1u64)]
  out := level6-cache-insert(current, position, bucket, prior).

level6-cache-refill(history<@ROW@>, input<[u8]>, position<u64>, stop<u64>) => (out<@ROW@>) :=
  out := (position < stop?
    | true => level6-cache-refill(level6-cache-index(history, input, position), input, position + 1u64, stop)
    | false => history).

level6-cache-skip(history<@ROW@>, input<[u8]>, position<u64>, stop<u64>, length<u64>) => (out<@ROW@>) :=
  out := ((position < stop && length - stop >= 5u64)?
    | true => level6-cache-refill(history, input, position, stop)
    | false => history).

level6-cache-visit(node<u64>, attempts<u64>) => (out<u64>) :=
  out := bits/or(node, bits/shift-left-wrap(attempts, @WIDTH@u64)).

level6-cache-prefix(history<@ROW@>, input<[u8]>, base<u64>, cutoff<u64>, key<u32>, group<u64>, attempts<u64>) => (out<u64>) :=
  first := bits/and(group, @MASK@u64)
  second := bits/shift-right-wrap(group, @WIDTH@u64)
  a := prefix-readable(input, bits/wrapping-add(base, first)) == key
  check-second := !a && attempts > 1u64 && second > cutoff
  b := (check-second? | true => prefix-readable(input, bits/wrapping-add(base, second)) == key | false => false)
  walk := check-second && !b && attempts > 2u64
  next := (walk? | true => level6-cache-load-link(history, second) | false => 0u64)
  out := (a?
    | true => level6-cache-visit(first, attempts)
    | false => (b?
      | true => level6-cache-visit(second, attempts - 1u64)
      | false => (bits/and(next, @MASK@u64) > cutoff?
        | true => level6-cache-prefix(history, input, base, cutoff, key, next, attempts - 2u64)
        | false => 0u64))).

level6-cache-tail-test(input<[u8]>, base<u64>, tail-base<u64>, key<u32>, tail-key<u32>, node<u64>) => (out<bool>) :=
  ending := prefix-readable(input, bits/wrapping-add(tail-base, node)) == tail-key
  out := (ending? | true => prefix-readable(input, bits/wrapping-add(base, node)) == key | false => false).

level6-cache-ending(history<@ROW@>, input<[u8]>, base<u64>, tail-base<u64>, cutoff<u64>, key<u32>, tail-key<u32>, group<u64>, attempts<u64>) => (out<u64>) :=
  first := bits/and(group, @MASK@u64)
  second := bits/shift-right-wrap(group, @WIDTH@u64)
  a := level6-cache-tail-test(input, base, tail-base, key, tail-key, first)
  check-second := !a && attempts > 1u64 && second > cutoff
  b := (check-second? | true => level6-cache-tail-test(input, base, tail-base, key, tail-key, second) | false => false)
  walk := check-second && !b && attempts > 2u64
  next := (walk? | true => level6-cache-load-link(history, second) | false => 0u64)
  out := (a?
    | true => level6-cache-visit(first, attempts)
    | false => (b?
      | true => level6-cache-visit(second, attempts - 1u64)
      | false => (bits/and(next, @MASK@u64) > cutoff?
        | true => level6-cache-ending(history, input, base, tail-base, cutoff, key, tail-key, next, attempts - 2u64)
        | false => 0u64))).

level6-cache-chain(history<@ROW@>, input<[u8]>, position<u64>, current<u64>, key<u32>, group<u64>, attempts<u64>, best<u64>, distance<u64>, maximum<u64>, nice<u64>) => (out<level6-match>) :=
  cutoff := @CUTOFF@
  visit := bits/and(group, @MASK@u64) > cutoff && attempts != 0u64 && best < nice
  base := bits/wrapping-sub(position, current)
  tail-at := bt-saturating-sub(best, 3u64)
  tail-base := bits/wrapping-add(base, tail-at)
  has-tail := tail-at != 0u64
  tail-key := ((visit && has-tail)? | true => prefix-readable(input, position + tail-at) | false => key)
  candidate := (visit?
    | true => (has-tail?
      | true => level6-cache-ending(history, input, base, tail-base, cutoff, key, tail-key, group, attempts)
      | false => level6-cache-prefix(history, input, base, cutoff, key, group, attempts))
    | false => 0u64)
  selected := bits/and(candidate, @MASK@u64)
  remaining := bits/shift-right-wrap(candidate, @WIDTH@u64)
  offset := bits/wrapping-sub(current, selected)
  prior := bits/wrapping-sub(position, offset)
  known := (tail-at <= 4u64? | true => tail-at + 4u64 | false => 4u64)
  length := (remaining != 0u64? | true => extend-length(input, position, prior, known, maximum) | false => best)
  better := length > best
  found := (better? | true => length | false => best)
  found-distance := (better? | true => offset | false => distance)
  walk := found < nice && remaining > 1u64
  next := (walk? | true => level6-cache-load-link(history, selected) | false => 0u64)
  out := (bits/and(next, @MASK@u64) > cutoff?
    | true => level6-cache-chain(history, input, position, current, key, next, remaining - 1u64, found, found-distance, maximum, nice)
    | false => {length: found, distance: found-distance}).

level6-cache-search(history<@ROW@>, input<[u8]>, position<u64>, floor<u64>, attempts<u64>, maximum<u64>, nice<u64>) => (out<level6-cache-search-result>) :=
  current := level6-cache-node(position)
  key := prefix-readable(input, position)
  bucket := level6-reference-bucket(key, position)
  head := history[bits/wrapping-add(bucket, 1u64)]
  earlier<u64> := head
  match := level6-cache-chain(history, input, position, current, key, earlier, attempts, floor, 0u64, maximum, nice)
  indexed := level6-cache-insert(history, position, bucket, head)
  out := {history: indexed, length: match.length, distance: match.distance}.

level6-cache-probe(history<@ROW@>, input<[u8]>, position<u64>, input-length<u64>, floor<u64>, attempts<u64>) => (out<level6-cache-search-result>) :=
  current := @WINDOW@
  maximum := bt-minimum(input-length - position, 258u64)
  nice := bt-minimum(maximum, 65u64)
  out := ((maximum >= 5u64)?
    | true => level6-cache-search(current, input, position, floor, attempts, maximum, nice)
    | false => {history: current, length: floor, distance: 0u64}).

"""

REBASE = """// Each occupied halfword crosses into the lower epoch. Expand
// its high bit into a mask of the fifteen lower bits in that lane.
level6-cache-rebase(cell<u32>) => (out<u32>) :=
  word := bt-word32(cell)
  active := bits/and(bits/shift-right-wrap(word, 15u64), 65537u64)
  out := bt-narrow32(bits/and(word, bits/wrapping-mul(active, 32767u64))).

level6-cache-window(history<[u32]:1,98304>, position<u64>) => (out<[u32]:1,98304>) :=
  slide := position != 0u64 && bits/and(position, 32767u64) == 0u64
  out := (slide? | true => level6-cache-rebase(history) | false => history).

"""


def parser_tail(source,row):
    start=source.index('level6-reference-record-literal(')
    stop=source.index('level6-sampled-anchor-count(',start)
    tail=source[start:stop].replace('[u16]:1,98304',row)
    pure=('level6-reference-prefers-next','level6-reference-literal-limit',
          'level6-reference-literal-total','level6-reference-minimum',
          'level6-minimum-ascii','level6-initial-minimum')
    for name in pure:
        tail,found=re.subn(rf'^{name}\([^\n]+\n.+?\n\n','',tail,count=1,flags=re.M|re.S)
        assert found==1,name
    for suffix in ('record-literal','record-match','lazy','accept','seek','block','blocks','compress','probe'):
        tail=tail.replace(f'level6-reference-{suffix}(',f'level6-cache-{suffix}(')
    substitutions={
        'level6-literal-run':'level6-cache-literal-run','level6-parse-step':'level6-cache-parse-step',
        'level6-parsed-block':'level6-cache-parsed-block','level6-skip-reference':'level6-cache-skip',
        'level6-zero-history':'level6-cache-zero-history',
    }
    for origin,other in substitutions.items():
        tail=tail.replace(origin,other)
    return tail


def main():
    cli=ArgumentParser(__doc__)
    cli.add_argument('origin',type=Path)
    cli.add_argument('destination',type=Path)
    cli.add_argument('--absolute',action='store_true')
    args=cli.parse_args()
    source=args.origin.read_text()
    if args.absolute:
        width,cell=32,'u64'
        replacements={'@ORDINAL@':'position + 1u64','@RING_ORDINAL@':'bits/wrapping-sub(ordinal, 1u64)',
                      '@NARROW@':'word','@WINDOW@':'history','@CUTOFF@':'bt-saturating-sub(current, 32768u64)'}
    else:
        width,cell=16,'u32'
        replacements={'@ORDINAL@':'bits/wrapping-add(32768u64, bits/and(position, 32767u64))','@RING_ORDINAL@':'ordinal',
                      '@NARROW@':'bt-narrow32(word)','@WINDOW@':'level6-cache-window(history, position)',
                      '@CUTOFF@':'current - 32768u64'}
    row=f'[{cell}]:1,98304'
    replacements.update({'@ROW@':row,'@CELL@':cell,'@WIDTH@':str(width),'@MASK@':str((1<<width)-1)})
    parser=HEADER
    for marker,value in replacements.items():
        parser=parser.replace(marker,value)
    parser=('' if args.absolute else REBASE)+parser+parser_tail(source,row)
    marker='level6-reference-compress-mixed(input<'
    assert source.count(marker)==1
    source=source.replace(marker,parser+marker)
    old='        | false => level6-reference-compress(input, output)))).'
    assert source.count(old)==1
    new=('''        | false => (length <= 4294967294u64?
          | true => level6-cache-compress(input, output)
          | false => level6-reference-compress(input, output))))).''' if args.absolute else
         '        | false => level6-cache-compress(input, output)))).')
    args.destination.write_text(source.replace(old,new))


if __name__=='__main__':
    main()
