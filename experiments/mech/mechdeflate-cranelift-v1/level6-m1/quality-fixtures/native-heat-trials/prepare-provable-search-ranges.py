"""Expose the search's existing bounds in the checked reads and links."""

from argparse import ArgumentParser
from pathlib import Path


def medium_ring(source):
    start = source.index('// One contiguous input below 10,000 bytes')
    end = source.index('level6-reference-compress-mixed(input<', start)
    parser = source[start:end]
    parser = parser.replace('75856', '82240').replace('75855u64', '82239u64')
    assert parser.count('75537u64') == 2
    parser = parser.replace('75537u64', '81921u64')
    for name,count in [('node',3),('ordinal',2)]:
        old=f'bits/wrapping-add(65536u64, {name})'
        assert parser.count(old)==count
        parser=parser.replace(old,f'level6-medium-link-slot({name})')
    first = parser.index('// Heads use the original 16-bit hash.')
    parser = parser[:first] + '''// The medium input has fewer than 10,000 positions. The low 14 bits
// therefore preserve every live ordinal. The entire link range is in
// the fixed row, followed by the 320 frequency cells.
level6-medium-link-slot(node<u64>) => (out<u64>) :=
  out := bits/wrapping-add(65536u64, bits/and(node, 16383u64)).

''' + parser[first:]
    return source[:start] + parser + source[end:]


def window_reads(source):
    start = source.index('level6-reference-equal-word(input<')
    stop = source.index('// A match with no known prefix',start)
    assert source.count('level6-reference-equal-word(') == 4
    read = '''// The chain admits only an older live node. The lead and ending
// words fit at the current position because the floor is below the
// admitted match length, so both also fit at the older position.
level6-reference-equal-word(input<[u8]>, at<u64>, key<u32>) => (out<bool>) :=
  out := prefix-readable(input, at) == key.

'''
    return source[:start] + read + source[stop:]


def main():
    cli=ArgumentParser(__doc__)
    cli.add_argument('origin',type=Path)
    cli.add_argument('destination',type=Path)
    cli.add_argument('mode',choices=('medium-ring','window-reads','both'))
    args=cli.parse_args()
    source=args.origin.read_text()
    if args.mode in ('medium-ring','both'):
        source=medium_ring(source)
    if args.mode in ('window-reads','both'):
        source=window_reads(source)
    args.destination.write_text(source)


if __name__=='__main__':
    main()
