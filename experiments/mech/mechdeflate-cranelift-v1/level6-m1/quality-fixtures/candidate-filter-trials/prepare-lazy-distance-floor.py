"""Raise the lazy search floor when every candidate is too far away."""

from argparse import ArgumentParser
from pathlib import Path


FLOOR = """// A lazy match of a given length can only get more expensive as the
// predecessor chain walks backward. Use its nearest position to bound
// the first length that could beat the pending match. Preserve every
// possible early stop at the nice length.
level6-lazy-distance-floor(prior<u64>, nearest<u64>, floor<u64>, maximum<u64>, nice<u64>) => (out<u64>) :=
  length := bits/shift-right-wrap(prior, 16u64)
  distance := bits/and(prior, 65535u64)
  limit := bits/wrapping-add(bits/leading-zeros(distance), 2u64)
  score := bits/leading-zeros(nearest)
  missing := (score > limit? | true => 0u64 | false => bits/wrapping-add(bits/shift-right-wrap(bits/wrapping-sub(limit, score), 2u64), 1u64))
  enough := bits/wrapping-add(length, missing)
  useful := bits/wrapping-sub(bt-minimum(enough, nice), 1u64)
  bound := (floor > useful? | true => floor | false => useful)
  out := (enough > maximum? | true => maximum | false => bound).

"""


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def medium(source):
    a = source.index('level6-medium-probe-position(history<')
    b = source.index('<level6-medium-tallied>', a)
    part = source[a:b]
    part = once(part, 'floor<u64>, attempts<u64>)', 'floor<u64>, prior<u64>)')
    part = once(part, '  match := (maximum >= 8u64?', '''  lazy := prior != 0u64
  nearest := bits/wrapping-sub(bits/wrapping-add(position, 1u64), node)
  bound := ((lazy && node != 0u64)? | true => level6-lazy-distance-floor(prior, nearest, floor, maximum, nice) | false => floor)
  attempts := (lazy? | true => 17u64 | false => 35u64)
  match := (maximum >= 8u64?''')
    part = part.replace('node, attempts, floor, 0u64', 'node, attempts, bound, 0u64')
    part = once(part, 'minimum - 1u64, 35u64)', 'minimum - 1u64, 0u64)')
    part = once(part, 'floor, 17u64)', 'floor, word)')
    return source[:a] + part + source[b:]


def long(source):
    a = source.index('level6-reference-search(history<')
    b = source.index('// The split counters', a)
    search = source[a:b]
    search = once(search, 'attempts<u64>, maximum<u64>, nice<u64>)', 'prior<u64>, maximum<u64>, nice<u64>)')
    search = once(search, '  match := level6-reference-chain(history, input, position, current, key, bt-word16(head), attempts, floor, 0u64, maximum, nice)',
                  '''  node := bt-word16(head)
  lazy := prior != 0u64
  nearest := bits/wrapping-sub(current, node)
  bound := ((lazy && node > current - 32768u64)? | true => level6-lazy-distance-floor(prior, nearest, floor, maximum, nice) | false => floor)
  attempts := (lazy? | true => 17u64 | false => 35u64)
  match := level6-reference-chain(history, input, position, current, key, node, attempts, bound, 0u64, maximum, nice)''')
    search = once(search, 'floor<u64>, attempts<u64>)', 'floor<u64>, prior<u64>)')
    search = once(search, 'floor, attempts, maximum, nice)', 'floor, prior, maximum, nice)')
    source = source[:a] + search + source[b:]
    source = once(source, '  next := (look?\n    | true => level6-reference-probe(history, input, position + 1u64, input-length, floor, 17u64)',
                  '''  prior := bits/or(bits/shift-left-wrap(length, 16u64), distance)
  next := (look?
    | true => level6-reference-probe(history, input, position + 1u64, input-length, floor, prior)''')
    return once(source, 'level6-reference-probe(history, input, position, input-length, minimum - 1u64, 35u64)',
                'level6-reference-probe(history, input, position, input-length, minimum - 1u64, 0u64)')


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('origin', type=Path)
    cli.add_argument('destination', type=Path)
    cli.add_argument('--include-window', action='store_true')
    args = cli.parse_args()
    source = medium(args.origin.read_text())
    if args.include_window:
        source = long(source)
    marker = 'level6-reference-bucket(key<u32>'
    args.destination.write_text(once(source, marker, FLOOR+marker))


if __name__ == '__main__':
    main()
