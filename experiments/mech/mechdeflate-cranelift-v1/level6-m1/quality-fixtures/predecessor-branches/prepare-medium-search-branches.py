"""Branch directly on eligible predecessors and skip empty probe preparation."""

from argparse import ArgumentParser
from pathlib import Path


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


LOOPS = """level6-medium-eligible-prefix(history<[u16]:1,75856>, input<[u8]>, query<u64>, required<u64>, node<u64>, attempts<u64>) => (out<u64>) :=
  prior := bits/wrapping-sub(node, 1u64)
  difference := bits/xor(query, word-readable(input, prior))
  out := (bits/and(difference, required) == 0u64?
    | true => level6-medium-prefix-record(difference, node, attempts)
    | false => (attempts > 1u64?
      | true => (bt-word16(history[bits/wrapping-add(65536u64, node)])?
        | 0u64 => 0u64
        | next => level6-medium-eligible-prefix(history, input, query, required, next, bits/wrapping-sub(attempts, 1u64)))
      | false => 0u64)).

level6-medium-ending-equals(input<[u8]>, prior<u64>, query<u64>, tail<u64>, ending<u32>) => (out<bool>) :=
  out := (prefix-readable(input, bits/wrapping-add(prior, tail)) == ending?
    | true => word-readable(input, prior) == query
    | false => false).

level6-medium-eligible-ending(history<[u16]:1,75856>, input<[u8]>, query<u64>, tail<u64>, ending<u32>, node<u64>, attempts<u64>) => (out<u64>) :=
  prior := bits/wrapping-sub(node, 1u64)
  out := (level6-medium-ending-equals(input, prior, query, tail, ending)?
    | true => level6-reference-found(node, attempts)
    | false => (attempts > 1u64?
      | true => (bt-word16(history[bits/wrapping-add(65536u64, node)])?
        | 0u64 => 0u64
        | next => level6-medium-eligible-ending(history, input, query, tail, ending, next, bits/wrapping-sub(attempts, 1u64)))
      | false => 0u64)).

"""


GATE = """level6-medium-probe-position(history<[u16]:1,75856>, input<[u8]>, position<u64>, maximum<u64>, floor<u64>, attempts<u64>) => (out<u64>) :=
  node := bt-word16(history[bits/wrapping-add(65537u64, position)])
  out := (node != 0u64?
    | true => level6-medium-probe-live(history, input, position, maximum, floor, attempts, node)
    | false => 0u64).

level6-medium-probe-live(history<[u16]:1,75856>, input<[u8]>, position<u64>, maximum<u64>, floor<u64>, attempts<u64>, node<u64>) => (out<u64>) :=
  nice := bt-minimum(maximum, 65u64)
  out := (maximum >= 8u64?
    | true => level6-medium-wide-walk(history, input, position, word-readable(input, position), maximum, nice, node, attempts, floor, 0u64)
    | false => level6-medium-walk(history, input, position, bt-word32(prefix-readable(input, position)), maximum, nice, node, attempts, floor, 0u64, 0u64, 0u32)).

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--direct", action="store_true")
    cli.add_argument("--gate", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    if args.direct:
        begin = source.index("level6-medium-eligible-prefix(history<")
        end = source.index("level6-medium-wide-candidate(history<", begin)
        source = source[:begin] + LOOPS + source[end:]
        source = once(source, """  limit := bt-saturating-sub(ordinal, tail)
  selected := (limit != 0u64? | true => node | false => 0u64)
  out := (selected != 0u64?""", "  out := (ordinal > tail?")
        source = once(source, "prefix-readable(input, offset), 0u64, selected, attempts)", "prefix-readable(input, offset), node, attempts)")
        source = once(source, "query, required, 0u64, selected, attempts)", "query, required, node, attempts)")
    if args.gate:
        begin = source.index("level6-medium-probe-position(history<")
        end = source.index("level6-medium-seek(history<", begin)
        source = source[:begin] + GATE + source[end:]
    args.destination.write_text(source)


if __name__ == "__main__":
    main()
