"""Extend matches from a contiguous span already confirmed by the search."""
from argparse import ArgumentParser
from pathlib import Path
from runpy import run_path


def transform(source, mode):
    prefix_only = mode == 'overlapping-prefix'
    begin = source.index('level6-window-advance(')
    end = source.index('level6-window-search(links<', begin)
    body = source[begin:end]
    pair = 'level6-extend-pairs(' in body
    if pair:
        old = ('level6-extend-pairs(input<[u8]>, position<u64>, prior<u64>, maximum<u64>)'
               ' => (out<u64>) :=')
        assert source.count(old) == 1
        source = source.replace(old, old.replace('maximum<u64>', 'start<u64>, maximum<u64>'))
        old = 'level6-extend-word-pair(input, position, prior, 4u64, maximum).'
        assert source.count(old) == 1
        source = source.replace(old, old.replace('4u64', 'start'))
        begin = source.index('level6-window-advance(')
        end = source.index('level6-window-search(links<', begin)
        body = source[begin:end]
        original = '  width := level6-extend-pairs(input, position, prior, maximum)\n'
        extension = 'level6-extend-pairs(input, position, prior, start, maximum)'
    else:
        original = '  width := extend-length(input, position, prior, 4u64, maximum)\n'
        extension = 'extend-length(input, position, prior, start, maximum)'
    if prefix_only:
        updated = f'''  overlap := (best >= 4u64) && (best <= 7u64)
  start := (overlap? | true => bits/wrapping-add(best, 1u64) | false => 4u64)
  width := {extension}
'''
    else:
        updated = f'''  small-gap := (best >= 8u64) && (best <= 15u64) && (maximum >= 12u64)
  gap := bits/wrapping-sub(best, 7u64)
  count := bits/wrapping-sub(64u64, bits/shift-left-wrap(gap, 3u64))
  same := (small-gap?
    | true => bits/shift-left-wrap(word-difference(input, position, prior, 4u64), count) == 0u64
    | false => true)
  known := ((best >= 4u64) && (best <= 7u64)) || small-gap
  start := (known? | true => bits/wrapping-add(best, 1u64) | false => 4u64)
  width := (same? | true => {extension} | false => best)
'''
    assert body.count(original) == 1
    note = ("// The prefix covers the first four bytes. "
            "The suffix covers bytes best - 3 through best.\n")
    return source[:begin] + note + body.replace(original, updated) + source[end:]


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('overlapping-prefix', 'one-word-gap'))
    args = parser.parse_args()
    p = Path(__file__).resolve().parent
    helper = run_path(str(p / 'compile-variant.py'))['compile_variant']
    helper(p, args.mode, transform)
