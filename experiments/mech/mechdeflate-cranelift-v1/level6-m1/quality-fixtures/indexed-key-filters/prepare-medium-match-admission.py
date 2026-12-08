"""Simplify the medium encoder's match record and literal scan."""

from argparse import ArgumentParser
from pathlib import Path


SEEK = """level6-medium-seek-probe(history<[u16]:1,75856>, input<[u8]>, position<u64>, end<u64>, floor<u64>) => (out<u64>) :=
  node := bt-word16(history[bits/wrapping-add(322u64, bits/and(position, 16383u64))])
  out := (node != 0u64?
    | true => level6-medium-probe-live(history, input, position, bt-minimum(bits/wrapping-sub(end, position), 258u64), floor, 35u64, node)
    | false => 0u64).

level6-medium-seek(history<[u16]:1,75856>, input<[u8]>, position<u64>, end<u64>, floor<u64>) => (out<level6-medium-seek-result>) :=
  history-span! := sequence/length(history) >= 75856u64
  last := bits/wrapping-sub(end, 4u64)
  out := (position < last?
    | true => (level6-medium-seek-probe(history, input, position, end, floor)?
      | probe => (bits/and(probe, 65535u64) == 0u64?
        | true => level6-medium-seek(level6-medium-increment(history, byte-readable(input, position)), input, bits/wrapping-add(position, 1u64), end, floor)
        | false => {history: history, position: position, word: probe}))
    | false => {history: level6-medium-tally-tail(history, input, position, end), position: position, word: 0u64}).

"""


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--seek", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-medium-prefix-record(difference<")
    end = source.index("level6-medium-probe-position(history<", start)
    body = source[start:end]
    # Trailing zeros is defined as 64 for zero. Both candidate loops
    # encode at least eight verified bytes when they need an extension.
    body = once(body, "  width := (difference == 0u64? | true => 8u64 | false => bits/shift-right-wrap(bits/trailing-zeros(difference), 3u64))",
                "  width := bits/shift-right-wrap(bits/trailing-zeros(difference), 3u64)")
    body = once(body, "    | true => level6-reference-found(node, attempts)",
                "    | true => bits/or(bits/shift-left-wrap(8u64, 24u64), level6-reference-found(node, attempts))")
    body = once(body, "  exact := interim != 0u64 && interim < 8u64", "  exact := interim < 8u64")
    source = source[:start] + body + source[end:]
    if args.seek:
        start = source.index("level6-medium-seek(history<")
        end = source.index("level6-medium-lazy(history<", start)
        source = source[:start] + SEEK + source[end:]
    args.destination.write_text(source)


if __name__ == "__main__":
    main()
