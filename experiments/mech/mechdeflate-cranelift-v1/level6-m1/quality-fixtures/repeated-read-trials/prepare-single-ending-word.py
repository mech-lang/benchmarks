"""Derive a single-read equality check for the four-byte match floor."""

from argparse import ArgumentParser
from pathlib import Path


def replace_once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def residue(delta, multiplier, mask):
    shift = (delta * multiplier) & mask
    return min(shift, (-shift) & mask)


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('origin', type=Path)
    cli.add_argument('library', type=Path)
    cli.add_argument('destination', type=Path)
    cli.add_argument('--floor-five', action='store_true')
    args = cli.parse_args()
    library = args.library.read_text()
    assert 'bits/wrapping-mul(wide, 506832829u64), 4294967295u64' in library
    multiplier = 506832829
    mask = (1 << 32) - 1
    # Two mixed words in one 16-bit bucket differ by less than 2**16.
    assert min(residue(delta, multiplier, mask) for delta in range(1, 256)) >= 65536
    if args.floor_five:
        possible = [delta for delta in range(1, 65536) if residue(delta, multiplier, mask) < 65536]
        # Number 37015 is the only possible difference in the low two bytes.
        assert possible == [37015]
    source = args.origin.read_text()
    start = source.index('level6-reference-chain(history<')
    stop = source.index('level6-reference-probe(history<', start)
    chain = source[start:stop]
    chain = replace_once(chain, 'position<u64>, current<u64>, key<u32>, node<u64>',
                         'position<u64>, current<u64>, key<u32>, regular<bool>, node<u64>')
    chain = replace_once(chain, '  has-tail := tail-at != 0u64',
                         '''  has-tail := tail-at != 0u64
  shared := regular && tail-at == 1u64
  one := !has-tail || shared''')
    if args.floor_five:
        chain = replace_once(chain, '  shared := regular && tail-at == 1u64',
                             '''  low := bits/and(bt-word32(key), 65535u64)
  unique := low > 28520u64 && low < 37015u64
  shared := regular && (tail-at == 1u64 || (tail-at == 2u64 && unique))''')
    chain = replace_once(chain, '''    | true => (has-tail?
      | true => level6-reference-find-suffix(history, input, base, tail-base, cutoff, key, tail-key, node, attempts)
      | false => level6-reference-find-prefix(history, input, base, cutoff, key, node, attempts))''',
                         '''    | true => (one?
      | true => level6-reference-find-prefix(history, input, tail-base, cutoff, tail-key, node, attempts)
      | false => level6-reference-find-suffix(history, input, base, tail-base, cutoff, key, tail-key, node, attempts))''')
    chain = replace_once(chain, '  length := ((remaining != 0u64)? | true => extend-length(input, position, prior, 4u64, maximum) | false => best)',
                         '''  known := (shared? | true => bits/wrapping-add(tail-at, 4u64) | false => 4u64)
  length := ((remaining != 0u64)? | true => extend-length(input, position, prior, known, maximum) | false => best)''')
    chain = replace_once(chain, 'position, current, key, next, remaining',
                         'position, current, key, regular, next, remaining')
    chain = replace_once(chain, '  match := level6-reference-chain(history, input, position, current, key, bt-word16(head)',
                         '  match := level6-reference-chain(history, input, position, current, key, bucket != 0u64, bt-word16(head)')
    explanation = """// In a regular bucket the hash and the last three prefix bytes
// determine the first byte. The special position-zero bucket still
// checks both words.
"""
    if args.floor_five:
        explanation = """// In a regular bucket the hash and the last three prefix bytes
// determine the first byte. The only ambiguous two-byte difference
// is 37015. A prefix between 28520 and 37015 excludes that difference
// in either direction. The position-zero bucket checks both words.
"""
    args.destination.write_text(source[:start] + explanation + chain + source[stop:])


if __name__ == '__main__':
    main()
