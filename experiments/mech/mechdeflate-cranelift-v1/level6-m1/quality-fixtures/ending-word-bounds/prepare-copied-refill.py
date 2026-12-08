"""Refill known copied prefixes without reading the old head."""

from argparse import ArgumentParser
from pathlib import Path


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


MEDIUM = """// The accepted match proves the next four bytes at every position
// before this refill bound. The copied-from position is nonzero.
level6-medium-index-copied-word(history<[u16]:1,75856>, position<u64>, distance<u64>, key<u32>) => (out<[u16]:1,75856>) :=
  bucket := bits/wrapping-add(lz-hash(key, 16u64), 1u64)
  prior := bt-narrow16(bits/wrapping-sub(bits/wrapping-add(position, 1u64), distance))
  out := level6-medium-insert(history, bucket, position, prior).

level6-medium-index-copied-four(history<[u16]:1,75856>, position<u64>, distance<u64>, word<u64>) => (out<[u16]:1,75856>) :=
  first := level6-medium-index-copied-word(history, position, distance, bt-narrow32(word))
  second := level6-medium-index-copied-word(first, position + 1u64, distance, bt-narrow32(bits/shift-right-wrap(word, 8u64)))
  third := level6-medium-index-copied-word(second, position + 2u64, distance, bt-narrow32(bits/shift-right-wrap(word, 16u64)))
  out := level6-medium-index-copied-word(third, position + 3u64, distance, bt-narrow32(bits/shift-right-wrap(word, 24u64))).

level6-medium-refill-copied(history<[u16]:1,75856>, input<[u8]>, position<u64>, stop<u64>, distance<u64>) => (out<[u16]:1,75856>) :=
  more := position < stop
  four := more && stop - position >= 4u64
  updated := (four?
    | true => level6-medium-index-copied-four(history, position, distance, word-readable(input, position))
    | false => (more?
      | true => level6-medium-index-copied-word(history, position, distance, prefix-readable(input, position))
      | false => history))
  out := (more?
    | true => level6-medium-refill-copied(updated, input, position + (four? | true => 4u64 | false => 1u64), stop, distance)
    | false => updated).

level6-medium-refill-match(history<[u16]:1,75856>, input<[u8]>, position<u64>, stop<u64>, distance<u64>) => (out<[u16]:1,75856>) :=
  bound := bt-saturating-sub(stop, @TRAIL@u64)
  move := distance <= @DISTANCE@u64 && position < bound
  copied := (move? | true => level6-medium-refill-copied(history, input, position, bound, distance) | false => history)
  next := (move? | true => bound | false => position)
  out := level6-medium-refill(copied, input, next, stop).

"""


WINDOW = """// A copied prefix is already present in the match dictionary. Both
// positions use the current window coordinates, even across a rebase.
level6-reference-index-copied(history<[u16]:1,98304>, input<[u8]>, position<u64>, stop<u64>, distance<u64>) => (out<[u16]:1,98304>) :=
  more := position < stop
  out := (more?
    | true => level6-reference-index-copied(level6-reference-copy-index(history, input, position, distance), input, position + 1u64, stop, distance)
    | false => history).

level6-reference-copy-index(history<[u16]:1,98304>, input<[u8]>, position<u64>, distance<u64>) => (out<[u16]:1,98304>) :=
  current := level6-history-window(history, position)
  bucket := lz-hash(prefix-readable(input, position), 16u64)
  node := bits/wrapping-add(32768u64, bits/and(position, 32767u64))
  prior := bt-narrow16(bits/wrapping-sub(node, distance))
  out := level6-reference-insert(current, position, bucket, prior).

level6-reference-refill-match(history<[u16]:1,98304>, input<[u8]>, position<u64>, stop<u64>, input-length<u64>, distance<u64>) => (out<[u16]:1,98304>) :=
  active := position < stop && input-length - stop >= 5u64
  bound := bt-saturating-sub(stop, @TRAIL@u64)
  move := active && distance <= @DISTANCE@u64 && position < bound
  copied := (move? | true => level6-reference-index-copied(history, input, position, bound, distance) | false => history)
  next := (move? | true => bound | false => position)
  out := level6-skip-reference(copied, input, next, stop, input-length).

"""


def medium(source, stop):
    helper = MEDIUM
    if stop:
        helper = once(helper,
            '''  prior := bt-narrow16(bits/wrapping-sub(bits/wrapping-add(position, 1u64), distance))
  out := level6-medium-insert(history, bucket, position, prior).''',
            '''  ordinal := bt-narrow16(bits/wrapping-add(position, 1u64))
  ~updated := history
  updated[bucket] = ordinal
  out := updated.''')
        # This linear dictionary has one initially empty link slot per input
        # position, so the omitted store leaves the link empty.
        helper = helper.replace('position<u64>, distance<u64>, key<u32>', 'position<u64>, key<u32>')
        helper = once(helper, 'index-copied-word(history, position, distance, bt-narrow32(word))',
                      'index-copied-word(history, position, bt-narrow32(word))')
        for term in ('first, position + 1u64', 'second, position + 2u64', 'third, position + 3u64'):
            helper = once(helper, f'index-copied-word({term}, distance,', f'index-copied-word({term},')
        helper = once(helper, 'index-copied-word(history, position, distance, prefix-readable',
                      'index-copied-word(history, position, prefix-readable')
        helper = once(helper, 'position<u64>, distance<u64>, word<u64>', 'position<u64>, word<u64>')
        helper = once(helper, 'index-copied-four(history, position, distance,',
                      'index-copied-four(history, position,')
        helper = once(helper, 'input<[u8]>, position<u64>, stop<u64>, distance<u64>) => (out<[u16]:1,75856>) :=\n  more',
                      'input<[u8]>, position<u64>, stop<u64>) => (out<[u16]:1,75856>) :=\n  more')
        helper = once(helper, 'false => 1u64), stop, distance)', 'false => 1u64), stop)')
        helper = once(helper, 'refill-copied(history, input, position, bound, distance)',
                      'refill-copied(history, input, position, bound)')
        helper = once(helper, '// before this refill bound. The copied-from position is nonzero.',
                      '// before this refill bound. Leave the unused predecessor slots empty.')
    source = once(source, 'level6-medium-increment(history<[u16]:1,75856>', helper + 'level6-medium-increment(history<[u16]:1,75856>')
    return once(source, 'level6-medium-refill(picked.history, input, start, stop)',
                'level6-medium-refill-match(picked.history, input, start, stop, distance)')


def window(source):
    source = once(source, 'level6-reference-accept(input<[u8]>, history<[u16]:1,98304>',
                  WINDOW + 'level6-reference-accept(input<[u8]>, history<[u16]:1,98304>')
    return once(source, 'level6-skip-reference(history, input, first, end, input-length)',
                'level6-reference-refill-match(history, input, first, end, input-length, distance)')


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('origin', type=Path)
    cli.add_argument('destination', type=Path)
    cli.add_argument('--scope', choices=('medium', 'window', 'both'), default='medium')
    cli.add_argument('--keep-tail', type=int, required=True)
    cli.add_argument('--distance', type=int, required=True)
    cli.add_argument('--stop', action='store_true')
    args = cli.parse_args()
    assert 4 <= args.keep_tail <= 24 and 0 < args.distance < 32768
    assert not args.stop or args.scope == 'medium'
    source = args.origin.read_text()
    if args.scope != 'window':
        source = medium(source, args.stop)
    if args.scope != 'medium':
        source = window(source)
    args.destination.write_text(source.replace('@TRAIL@', str(args.keep_tail - 1)).replace('@DISTANCE@', str(args.distance)))


if __name__ == '__main__':
    main()
