"""Walk a checked match by advancing its two read cursors."""

from argparse import ArgumentParser
from pathlib import Path


DEFINITIONS = """// Both cursors advance together inside the source span admitted at entry.
level6-extension-cursor(input<[u8]>, left<u64>, right<u64>, limit<u64>, length<u64>, maximum<u64>) => (out<u64>) :=
  remaining := bits/wrapping-sub(limit, left)
  wide := remaining >= 8u64
  delta := (wide? | true => bits/xor(word-readable(input, left), word-readable(input, right)) | false => 0u64)
  out := (wide?
    | true => (delta == 0u64?
      | true => level6-extension-cursor(input, bits/wrapping-add(left, 8u64), bits/wrapping-add(right, 8u64), limit, bits/wrapping-add(length, 8u64), maximum)
      | false => bits/wrapping-add(length, bits/shift-right-wrap(bits/trailing-zeros(delta), 3u64)))
    | false => @TAIL@).

level6-extend-admitted(input<[u8]>, position<u64>, prior<u64>, start<u64>, maximum<u64>) => (out<u64>) :=
  limit := position + maximum
  span! := limit <= sequence/length(input) && prior < position
  out := (start < maximum?
    | true => level6-extension-cursor(input, bits/wrapping-add(position, start), bits/wrapping-add(prior, start), limit, start, maximum)
    | false => start).

"""

TAILS = {
    'cursor': 'bits/wrapping-add(length, extend-tail(input, left, right, 0u64, remaining))',
    'overlap': 'level6-extension-last(input, left, right, length, remaining, maximum)',
}

OVERLAP = """// The last complete word can overlap bytes already compared equal.
// A nonempty end fragment in a shorter match uses the ordinary byte loop.
level6-extension-last(input<[u8]>, left<u64>, right<u64>, length<u64>, remaining<u64>, maximum<u64>) => (out<u64>) :=
  back := bits/wrapping-sub(8u64, remaining)
  out := (remaining != 0u64?
    | true => (maximum >= 8u64?
      | true => level6-extension-overlap(input, left, right, maximum, back)
      | false => bits/wrapping-add(length, extend-tail(input, left, right, 0u64, remaining)))
    | false => length).

level6-extension-overlap(input<[u8]>, left<u64>, right<u64>, maximum<u64>, back<u64>) => (out<u64>) :=
  a := word-readable(input, bits/wrapping-sub(left, back))
  b := word-readable(input, bits/wrapping-sub(right, back))
  equal := bits/shift-right-wrap(bits/trailing-zeros(bits/xor(a, b)), 3u64)
  out := bits/wrapping-add(bits/wrapping-sub(maximum, 8u64), equal).

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('origin', type=Path)
    cli.add_argument('destination', type=Path)
    cli.add_argument('mode', choices=tuple(TAILS))
    args = cli.parse_args()
    source = args.origin.read_text()
    helper = DEFINITIONS.replace('@TAIL@', TAILS[args.mode])
    if args.mode == 'overlap':
        helper = OVERLAP + helper
    else:
        helper = helper.replace(', maximum<u64>) => (out<u64>) :=\n  remaining',
                                ') => (out<u64>) :=\n  remaining')
        helper = helper.replace('limit, bits/wrapping-add(length, 8u64), maximum)', 'limit, bits/wrapping-add(length, 8u64))')
        helper = helper.replace('limit, start, maximum)', 'limit, start)')
    for start in ('4u64', 'start', 'room'):
        old = f'extend-length(input, position, prior, {start}, maximum)'
        assert source.count(old) == (2 if start == 'start' else 1)
        source = source.replace(old, old.replace('extend-length', 'level6-extend-admitted'))
    marker = 'level6-reference-find-prefix(history<'
    assert source.count(marker) == 1
    args.destination.write_text(source.replace(marker, helper + marker))


if __name__ == '__main__':
    main()
