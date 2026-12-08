"""Use an absent ending word to finish an exactly bounded short match."""

from argparse import ArgumentParser
from pathlib import Path


HELPER = """// Adjacent first and ending words prove a contiguous prefix. If
// a longer ending word has no indexed source, older candidates
// cannot improve that prefix and the first match is exact.
level6-reference-no-longer-ending(history<[u16]:1,98304>, input<[u8]>, position<u64>, tail<u64>, cutoff<u64>) => (out<bool>) :=
  word := prefix-readable(input, bits/wrapping-add(position, tail))
  slot := bits/wrapping-add(lz-hash(word, 16u64), 1u64)
  recent := bt-word16(history[slot])
  out := recent <= bits/wrapping-add(cutoff, tail).

"""


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument('origin', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--through-seven', action='store_true')
    args = parser.parse_args()
    source = args.origin.read_text()
    begin = source.index('level6-reference-chain(history<')
    end = source.index('level6-reference-search(history<', begin)
    chain = source[begin:end]
    length = 'best + 1u64' if args.through_seven else '4u64'
    match = 'best >= 3u64 && best < 8u64' if args.through_seven else 'best == 3u64'
    chain = once(chain,
        '  length := ((remaining != 0u64)? | true => extend-length(input, position, prior, 4u64, maximum) | false => best)',
        f'''  proved := {length}
  tail := bits/wrapping-sub(proved, 3u64)
  eligible := remaining > 1u64 && {match} && proved < maximum && offset > tail
  capped := (eligible? | true => level6-reference-no-longer-ending(history, input, position, tail, cutoff) | false => false)
  length := (capped?
    | true => proved
    | false => ((remaining != 0u64)? | true => extend-length(input, position, prior, 4u64, maximum) | false => best))''')
    chain = once(chain, '  walk := (found < nice) && (remaining > 1u64)',
                 '  walk := !capped && (found < nice) && (remaining > 1u64)')
    args.destination.write_text(source[:begin] + HELPER + chain + source[end:])


if __name__ == '__main__':
    main()
