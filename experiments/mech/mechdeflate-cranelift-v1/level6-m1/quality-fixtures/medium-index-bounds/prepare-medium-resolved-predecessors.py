"""Keep unsuccessful probes out of the match-refinement path."""

from argparse import ArgumentParser
from pathlib import Path
import re


PROBE = """// A zero candidate record exhausted the relevant part of the chain.
// Only a live record needs a match extension or another predecessor.
@NAME@(history<[u16]:1,75856>, input<[u8]>, position<u64>, query<u64>, @LIMITS@node<u64>, attempts<u64>, result<u64>) => (out<u64>) :=
@SPAN@  best := bits/shift-right-wrap(result, 16u64)
  found := level6-medium-wide-candidate(history, input, position, query, node, attempts, best)
  match := (found == 0u64?
    | true => result
    | false => @NAME@-refine(input, position, @ARG_MAX@found, best, result))
  remaining := bits/and(bits/shift-right-wrap(found, 16u64), 255u64)
  ordinal := bits/and(found, 65535u64)
  out := (remaining <= 1u64?
    | true => match
    | false => (bits/shift-right-wrap(match, 16u64) >= @NICE@?
      | true => match
      | false => (bt-word16(history[@LINK@])?
        | 0u64 => match
        | next => @NAME@(history, input, position, query, @ARG_LIMITS@next, bits/wrapping-sub(remaining, 1u64), match)))).

@NAME@-refine(input<[u8]>, position<u64>, @MAX_PARAM@found<u64>, best<u64>, result<u64>) => (out<u64>) :=
  ordinal := bits/and(found, 65535u64)
  interim := bits/shift-right-wrap(found, 24u64)
  prior := bits/wrapping-sub(ordinal, 1u64)
  room := ((best >= 8u64 && best <= 11u64)? | true => bits/wrapping-add(best, 1u64) | false => 8u64)
  exact := interim != 0u64 && interim < 8u64
  length := (exact? | true => interim | false => extend-length(input, position, prior, room, @MAXIMUM@))
  out := (length > best?
    | true => bits/or(bits/shift-left-wrap(length, 16u64), bits/wrapping-sub(position, prior))
    | false => result).

"""


def definition(name, link, span, fixed):
    return (PROBE.replace("@NAME@", name).replace("@LINK@", link).replace("@SPAN@", span)
            .replace("@LIMITS@", "" if fixed else "maximum<u64>, nice<u64>, ")
            .replace("@ARG_LIMITS@", "" if fixed else "maximum, nice, ")
            .replace("@MAX_PARAM@", "" if fixed else "maximum<u64>, ")
            .replace("@ARG_MAX@", "" if fixed else "maximum, ")
            .replace("@MAXIMUM@", "258u64" if fixed else "maximum")
            .replace("@NICE@", "65u64" if fixed else "nice"))


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--fixed-limit", action="store_true")
    cli.add_argument("--first-four", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-medium-wide-walk(history<[u16]:1,75856>")
    stop = source.index("level6-medium-probe-position(history<", start)
    walk = source[start:stop]
    assert walk.count("bt-word16(history[") == 1
    link = walk.split("bt-word16(history[", 1)[1].split("]", 1)[0]
    span = re.search(r"^  history-span!.*\n", walk, flags=re.M)
    span = span[0] if span else ""
    name = "level6-medium-resolved-probe"
    constant = "level6-medium-resolved-full"
    functions = definition(name, link, span, False)
    ordinary = f"{name}(history, input, position, word-readable(input, position), maximum, nice, node, attempts, bits/shift-left-wrap(floor, 16u64))"
    if args.fixed_limit:
        functions += definition(constant, link, span, True)
        fixed = f"{constant}(history, input, position, word-readable(input, position), node, attempts, bits/shift-left-wrap(floor, 16u64))"
        ordinary = f"(maximum == 258u64? | true => {fixed} | false => {ordinary})"
    if args.first_four:
        generic = "  found := level6-medium-wide-candidate(history, input, position, query, node, attempts, best)"
        functions = functions.replace(generic, """  found := (best == 3u64?
    | true => level6-medium-eligible-prefix(history, input, query, 4294967295u64, node, attempts)
    | false => level6-medium-wide-candidate(history, input, position, query, node, attempts, best))""")
    tail = source[stop:]
    base = "level6-medium-wide-walk(history, input, position, word-readable(input, position), maximum, nice, node, attempts, floor, 0u64)"
    assert tail.count(base) == 1
    tail = tail.replace(base, f"(floor < nice? | true => {ordinary} | false => 0u64)")
    args.destination.write_text(source[:start] + functions + tail)


if __name__ == "__main__":
    main()
