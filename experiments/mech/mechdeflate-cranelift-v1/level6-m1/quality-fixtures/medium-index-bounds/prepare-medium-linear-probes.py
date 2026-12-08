"""Simplify wide probes while preserving the newest-first search order."""

from argparse import ArgumentParser
from pathlib import Path
import re


LINEAR = """// Continue in the same predecessor order with the same probe budget.
// An eight-byte equality can extend. Other candidates end at the
// first differing byte computed by the trailing-zero count.
level6-medium-linear-probe(history<[u16]:1,75856>, input<[u8]>, position<u64>, query<u64>, maximum<u64>, nice<u64>, node<u64>, attempts<u64>, result<u64>) => (out<u64>) :=
  best := bits/shift-right-wrap(result, 16u64)
  prior := bits/wrapping-sub(node, 1u64)
  delta := bits/xor(query, word-readable(input, prior))
  prefix := bits/shift-right-wrap(bits/trailing-zeros(delta), 3u64)
  length := (delta == 0u64? | true => extend-length(input, position, prior, 8u64, maximum) | false => prefix)
  improved := length > best
  selected := (improved? | true => length | false => best)
  match := (improved?
    | true => bits/or(bits/shift-left-wrap(length, 16u64), bits/wrapping-sub(position, prior))
    | false => result)
  out := (attempts <= 1u64?
    | true => match
    | false => (selected >= nice?
      | true => match
      | false => (bt-word16(history[bits/wrapping-add(@LINK@u64, node)])?
        | 0u64 => match
        | next => level6-medium-linear-probe(history, input, position, query, maximum, nice, next, bits/wrapping-sub(attempts, 1u64), match)))).

"""


SINGLE = """// With one predecessor, only its match width can change the result.
// The longer chain keeps the usual ending-word and attempt bounds.
level6-medium-single-probe(history<[u16]:1,75856>, input<[u8]>, position<u64>, query<u64>, maximum<u64>, nice<u64>, node<u64>, attempts<u64>, floor<u64>) => (out<u64>) :=
  next := bt-word16(history[bits/wrapping-add(@LINK@u64, node)])
  out := (next != 0u64?
    | true => level6-medium-wide-walk(history, input, position, query, maximum, nice, node, attempts, floor, 0u64)
    | false => level6-medium-single-width(input, position, query, maximum, node, floor)).

level6-medium-single-width(input<[u8]>, position<u64>, query<u64>, maximum<u64>, node<u64>, floor<u64>) => (out<u64>) :=
  prior := bits/wrapping-sub(node, 1u64)
  delta := bits/xor(query, word-readable(input, prior))
  prefix := bits/shift-right-wrap(bits/trailing-zeros(delta), 3u64)
  length := (delta == 0u64? | true => extend-length(input, position, prior, 8u64, maximum) | false => prefix)
  out := (length > floor?
    | true => bits/or(bits/shift-left-wrap(length, 16u64), bits/wrapping-sub(position, prior))
    | false => 0u64).

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("mode", choices=("single", "linear", "masked"))
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-medium-eligible-prefix(history<")
    stop = source.index("level6-medium-probe-position(history<", start)
    match = re.search(r"wrapping-add\((6553[67])u64, node\)", source[start:stop])
    assert match
    link = match[1]
    marker = "level6-medium-probe-live(history<[u16]:1,75856>"
    start = source.index(marker, stop)
    old = "level6-medium-wide-walk(history, input, position, word-readable(input, position), maximum, nice, node, attempts, floor, 0u64)"
    if args.mode == "single":
        definition = SINGLE
        new = "level6-medium-single-probe(history, input, position, word-readable(input, position), maximum, nice, node, attempts, floor)"
    else:
        definition = LINEAR
        if args.mode == "masked":
            prior = "  length := (delta == 0u64? | true => extend-length(input, position, prior, 8u64, maximum) | false => prefix)"
            definition = definition.replace(prior,
                """  required := bits/shift-right-wrap(18446744073709551615u64, bits/shift-left-wrap(bits/wrapping-sub(7u64, bt-minimum(best, 7u64)), 3u64))
  length := (bits/and(delta, required) == 0u64?
    | true => (delta == 0u64? | true => extend-length(input, position, prior, 8u64, maximum) | false => prefix)
    | false => best)""")
        new = "level6-medium-linear-probe(history, input, position, word-readable(input, position), maximum, nice, node, attempts, bits/shift-left-wrap(floor, 16u64))"
    tail = source[start:]
    assert tail.count(old) == 1 and tail.count("  out := (maximum >= 8u64?") == 1
    tail = tail.replace(old, f"(floor < nice? | true => {new} | false => 0u64)")
    args.destination.write_text(source[:start] + definition.replace("@LINK@", link) + tail)


if __name__ == "__main__":
    main()
