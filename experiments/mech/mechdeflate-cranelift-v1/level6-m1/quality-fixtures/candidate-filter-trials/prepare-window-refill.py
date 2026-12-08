"""Batch long-parser refills inside one sliding-window epoch."""

from argparse import ArgumentParser
from pathlib import Path


REFILL = """// The refill caller admits the readable span through the fourth key.
// Its epoch bound keeps all four ordinals in the same window.
level6-reference-refill-entry(history<[u16]:1,98304>, word<u32>, ordinal<u64>) => (out<[u16]:1,98304>) :=
  bucket := bits/wrapping-add(lz-hash(word, 16u64), 1u64)
  prior := history[bucket]
  ~next := history
  next[bucket] = bt-narrow16(ordinal)
  next[bits/wrapping-add(32769u64, ordinal)] = prior
  out := next.

level6-reference-refill-four(history<[u16]:1,98304>, word<u64>, ordinal<u64>) => (out<[u16]:1,98304>) :=
  first := level6-reference-refill-entry(history, bt-narrow32(word), ordinal)
  second := level6-reference-refill-entry(first, bt-narrow32(bits/shift-right-wrap(word, 8u64)), bits/wrapping-add(ordinal, 1u64))
  third := level6-reference-refill-entry(second, bt-narrow32(bits/shift-right-wrap(word, 16u64)), bits/wrapping-add(ordinal, 2u64))
  out := level6-reference-refill-entry(third, bt-narrow32(bits/shift-right-wrap(word, 24u64)), bits/wrapping-add(ordinal, 3u64)).

level6-reference-refill-epoch(history<[u16]:1,98304>, input<[u8]>, position<u64>, stop<u64>, ordinal<u64>) => (out<[u16]:1,98304>) :=
  left := bits/wrapping-sub(stop, position)
  more := left != 0u64
  four := left >= 4u64
  advanced := (four?
    | true => level6-reference-refill-four(history, word-readable(input, position), ordinal)
    | false => (more?
      | true => level6-reference-refill-entry(history, prefix-readable(input, position), ordinal)
      | false => history))
  step := (four? | true => 4u64 | false => 1u64)
  out := (more?
    | true => level6-reference-refill-epoch(advanced, input, bits/wrapping-add(position, step), stop, bits/wrapping-add(ordinal, step))
    | false => advanced).

// Only skipped match interiors enter this refill. Position zero is
// handled by the ordinary probe, before a match can skip any position.
level6-index-reference-range(history<[u16]:1,98304>, input<[u8]>, position<u64>, stop<u64>) => (out<[u16]:1,98304>) :=
  slot := bits/and(position, 32767u64)
  count := bt-minimum(bits/wrapping-sub(stop, position), bits/wrapping-sub(32768u64, slot))
  epoch-stop := bits/wrapping-add(position, count)
  current := level6-history-window(history, position)
  advanced := level6-reference-refill-epoch(current, input, position, epoch-stop, bits/wrapping-add(32768u64, slot))
  out := (epoch-stop < stop?
    | true => level6-index-reference-range(advanced, input, epoch-stop, stop)
    | false => advanced).

"""


PARALLEL = """// Load the four heads together. If a hash repeats, the most recent
// position in this batch precedes it, ahead of the previously saved head.
level6-reference-refill-slot(word<u64>) => (out<u64>) :=
  out := bits/wrapping-add(lz-hash(bt-narrow32(word), 16u64), 1u64).

level6-reference-refill-four(history<[u16]:1,98304>, word<u64>, ordinal<u64>) => (out<[u16]:1,98304>) :=
  a := level6-reference-refill-slot(word)
  b := level6-reference-refill-slot(bits/shift-right-wrap(word, 8u64))
  c := level6-reference-refill-slot(bits/shift-right-wrap(word, 16u64))
  d := level6-reference-refill-slot(bits/shift-right-wrap(word, 24u64))
  at := bt-narrow16(ordinal)
  bt := bt-narrow16(bits/wrapping-add(ordinal, 1u64))
  ct := bt-narrow16(bits/wrapping-add(ordinal, 2u64))
  dt := bt-narrow16(bits/wrapping-add(ordinal, 3u64))
  first := history[a]
  second := (a == b? | true => at | false => history[b])
  third := (b == c? | true => bt | false => (a == c? | true => at | false => history[c]))
  fourth := (c == d? | true => ct | false => (b == d? | true => bt | false => (a == d? | true => at | false => history[d])))
  link := bits/wrapping-add(32769u64, ordinal)
  ~next := history
  next[a] = at
  next[b] = bt
  next[c] = ct
  next[d] = dt
  next[link] = first
  next[bits/wrapping-add(link, 1u64)] = second
  next[bits/wrapping-add(link, 2u64)] = third
  next[bits/wrapping-add(link, 3u64)] = fourth
  out := next.

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('origin', type=Path)
    cli.add_argument('destination', type=Path)
    cli.add_argument('--parallel-buckets', action='store_true')
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index('level6-index-reference-position(history<')
    end = source.index('level6-skip-reference(history<', start)
    assert source.count('level6-index-reference-position(') == 2
    assert source.count('level6-index-reference-range(') == 3
    refill = REFILL
    if args.parallel_buckets:
        begin = refill.index('level6-reference-refill-four(history<')
        stop = refill.index('level6-reference-refill-epoch(history<', begin)
        refill = refill[:begin] + PARALLEL + refill[stop:]
    args.destination.write_text(source[:start] + refill + source[end:])


if __name__ == '__main__':
    main()
