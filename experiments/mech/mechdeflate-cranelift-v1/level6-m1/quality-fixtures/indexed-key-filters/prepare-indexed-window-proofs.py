"""Make the checked predecessor reads share an admitted input window."""

from argparse import ArgumentParser
from pathlib import Path


INTERIOR = """// A live distance is in 1..32,767 and cannot reach before the input.
// Relative to the admitted origin, every candidate is a 15-bit offset.
// The ending word adds at most 63 bytes, and the link uses one row cell.
level6-indexed-interior-suffix(links<[u16]:1,_>, input<[u8]>, origin<u64>, width<u64>, key<u32>, tail<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => (out<u64>) :=
  base := bits/and(origin, 1048575u64)
  input-window! := base + 32834u64 <= sequence/length(input)
  index-window! := base + 32768u64 <= sequence/length(links)
  coordinate := bits/and(bits/wrapping-sub(width, distance), 32767u64)
  prior := bits/wrapping-add(base, coordinate)
  end-offset := bits/wrapping-add(coordinate, bits/and(tail, 63u64))
  ending := prefix-readable(input, bits/wrapping-add(base, end-offset)) == tail-key
  matched := (ending? | true => prefix-readable(input, prior) == key | false => false)
  out := (matched?
    | true => level6-reference-found(distance, attempts)
    | false => (attempts > 1u64?
      | true => (bt-word16(links[bits/wrapping-add(prior, 1u64)])?
        | gap => (bits/wrapping-add(distance, gap)?
          | next => (next < 32768u64?
            | true => level6-indexed-interior-suffix(links, input, base, width, key, tail, tail-key, next, bits/wrapping-sub(attempts, 1u64))
            | false => 0u64)))
      | false => 0u64)).

level6-indexed-ending-scan(links<[u16]:1,_>, input<[u8]>, position<u64>, key<u32>, tail<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => (out<u64>) :=
  width := bt-minimum(position, 32767u64)
  origin := bits/wrapping-sub(position, width)
  available := sequence/length(input)
  entries := sequence/length(links)
  interior := available >= 32834u64 && entries >= 32768u64 && origin <= bits/wrapping-sub(available, 32834u64) && origin <= bits/wrapping-sub(entries, 32768u64)
  out := (interior?
    | true => level6-indexed-interior-suffix(links, input, origin, width, key, tail, tail-key, distance, attempts)
    | false => level6-indexed-suffix(links, input, position, key, tail, tail-key, distance, attempts)).

"""


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def direct(section):
    section = once(section, "  step := level6-indexed-current(links, prior)",
                   """  link-index! := prior < sequence/length(links)
  step := level6-indexed-current(links, prior)""")
    section = once(section, "  out := (prefix-readable(input, prior) == key?",
                   """  prefix-window! := prior + 4u64 <= sequence/length(input)
  out := (prefix-readable(input, prior) == key?""")
    return once(section, "  out := (prefix-readable(input, bits/wrapping-add(prior, tail)) == tail-key?",
                """  ending-window! := prior + tail + 4u64 <= sequence/length(input)
  out := (prefix-readable(input, bits/wrapping-add(prior, tail)) == tail-key?""")


def interior(section):
    section = once(section, "level6-indexed-ending(links<", INTERIOR + "level6-indexed-ending(links<")
    return once(section, "  out := (older < 32768u64?\n    | true => level6-indexed-suffix(",
                "  out := (older < 32768u64?\n    | true => level6-indexed-ending-scan(")


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("mode", choices=("direct", "interior"))
    args = cli.parse_args()
    source = args.origin.read_text()
    begin = source.index("level6-indexed-current(links<")
    end = source.index("<level6-indexed-match> :=", begin)
    section = source[begin:end]
    transformed = direct(section) if args.mode == "direct" else interior(section)
    args.destination.write_text(source[:begin] + transformed + source[end:])


if __name__ == "__main__":
    main()
