"""Keep the initial match floor and empty predecessor path outside probe work."""

from argparse import ArgumentParser
from pathlib import Path


SEEK = """level6-medium-seek(history<[u16]:1,75856>, input<[u8]>, position<u64>, end<u64>, floor<u64>) => (out<level6-medium-seek-result>) :=
  history-span! := sequence/length(history) >= 75856u64
  last := bits/wrapping-sub(end, 4u64)
  more := position < last
  node := (more? | true => bt-word16(history[bits/wrapping-add(322u64, bits/and(position, 16383u64))]) | false => 0u64)
  probe := (node != 0u64?
    | true => level6-medium-probe-live(history, input, position, bt-minimum(bits/wrapping-sub(end, position), 258u64), floor, 35u64, node)
    | false => 0u64)
  out := (more?
    | true => (bits/and(probe, 65535u64) == 0u64?
      | true => level6-medium-seek(level6-medium-increment(history, byte-readable(input, position)), input, bits/wrapping-add(position, 1u64), end, floor)
      | false => {history: history, position: position, word: probe})
    | false => {history: level6-medium-tally-tail(history, input, position, end), position: position, word: 0u64}).

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    source = args.origin.read_text()
    begin = source.index("level6-medium-seek(history<")
    end = source.index("level6-medium-lazy(history<", begin)
    source = source[:begin] + SEEK + source[end:]
    begin = source.index("level6-medium-parse(history<")
    end = source.index("level6-medium-empty-history()", begin)
    parse = source[begin:end]
    assert parse.count("minimum") == 3
    source = source[:begin] + parse.replace("minimum", "floor") + source[end:]
    build_call = "  parsed := level6-medium-parse(history, input, tokens, 0u64, length, minimum)"
    assert source.count(build_call) == 1
    source = source.replace(build_call, "  parsed := level6-medium-parse(history, input, tokens, 0u64, length, minimum - 1u64)")
    args.destination.write_text(source)


if __name__ == "__main__":
    main()
