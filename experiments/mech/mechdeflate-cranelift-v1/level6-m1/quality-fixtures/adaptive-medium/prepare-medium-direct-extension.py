"""Read match words directly inside the checked extension window."""

from argparse import ArgumentParser
from pathlib import Path


EXTENSION = """// The caller admits both positions and the complete readable range.
// A full-word visit stays inside that range on both sides of the match.
level6-medium-extend-words(input<[u8]>, position<u64>, prior<u64>, at<u64>, maximum<u64>) => <u64>
  | (input, position, prior, at, maximum) => (bits/wrapping-add(at, 8u64) <= maximum?
      | false => extend-tail(input, position, prior, at, maximum)
      | true => (bits/xor(word-readable(input, bits/wrapping-add(position, at)), word-readable(input, bits/wrapping-add(prior, at)))?
          | 0u64 => level6-medium-extend-words(input, position, prior, bits/wrapping-add(at, 8u64), maximum)
          | difference => bits/wrapping-add(at, bits/shift-right-wrap(bits/trailing-zeros(difference), 3u64)))).

level6-medium-extend(input<[u8]>, position<u64>, prior<u64>, start<u64>, maximum<u64>) => (out<u64>) :=
  window! := (position + maximum <= sequence/length(input)) && (prior < position)
  out := level6-medium-extend-words(input, position, prior, start, maximum).

"""


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("origin", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-medium-resolved-probe-refine(input<")
    stop = source.index("level6-medium-probe-position(", start)
    refine = source[start:stop]
    original = "extend-length(input, position, prior, room, maximum)"
    assert refine.count(original) == 1
    refine = refine.replace(original, "level6-medium-extend(input, position, prior, room, maximum)")
    args.destination.write_text(source[:start] + EXTENSION + refine + source[stop:])


if __name__ == "__main__":
    main()
