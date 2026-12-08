"""Count each medium-block literal run after the parser chooses its match."""

from argparse import ArgumentParser
from pathlib import Path


PACKED = """// All four literal positions fall before the selected match.
level6-medium-tally-four(history<[u16]:1,75856>, word<u64>) => (out<[u16]:1,75856>) :=
  a := bits/and(word, 255u64)
  b := bits/and(bits/shift-right-wrap(word, 8u64), 255u64)
  c := bits/and(bits/shift-right-wrap(word, 16u64), 255u64)
  d := bits/shift-right-wrap(word, 24u64)
  first := level6-medium-increment(history, a)
  second := level6-medium-increment(first, b)
  third := level6-medium-increment(second, c)
  out := level6-medium-increment(third, d).

level6-medium-tally-tail(history<[u16]:1,75856>, input<[u8]>, position<u64>, end<u64>) => (out<[u16]:1,75856>) :=
  left := end - position
  out := (left >= 4u64?
    | true => level6-medium-tally-tail(level6-medium-tally-four(history, bt-word32(prefix-readable(input, position))), input, position + 4u64, end)
    | false => ((left != 0u64)?
      | true => level6-medium-tally-tail(level6-medium-increment(history, byte-readable(input, position)), input, position + 1u64, end)
      | false => history)).

"""


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('origin', type=Path)
    cli.add_argument('destination', type=Path)
    cli.add_argument('--packed', action='store_true')
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index('level6-medium-seek(history<')
    stop = source.index('level6-medium-empty-history()', start)
    body = source[start:stop]
    body = once(body, '    | false => {history: level6-medium-tally-tail(history, input, position, end), word: 0u64})',
                '    | false => {history: history, word: 0u64})')
    body = once(body, 'level6-medium-seek(level6-medium-increment(probe.history, byte-readable(input, position)),',
                'level6-medium-seek(probe.history,')
    body = once(body, '    | false => {history: probe.history, position: position, word: probe.word}).',
                '    | false => {history: probe.history, position: (more? | true => position | false => end), word: probe.word}).')
    body = once(body, 'level6-medium-lazy(level6-medium-increment(probe.history, byte-readable(input, position)),',
                'level6-medium-lazy(probe.history,')
    body = once(body, '''  indexed := ((more && end - stop >= 5u64)?
    | true => level6-medium-refill(picked.history, input, start, stop)
    | false => picked.history)''',
                '''  tallied := level6-medium-tally-tail(picked.history, input, position, picked.position)
  indexed := ((more && end - stop >= 5u64)?
    | true => level6-medium-refill(tallied, input, start, stop)
    | false => tallied)''')
    source = source[:start] + body + source[stop:]
    if args.packed:
        start = source.index('level6-medium-tally-tail(history<')
        stop = source.index('level6-medium-tally-match(history<', start)
        source = source[:start] + PACKED + source[stop:]
    args.destination.write_text(source)


if __name__ == '__main__':
    main()
