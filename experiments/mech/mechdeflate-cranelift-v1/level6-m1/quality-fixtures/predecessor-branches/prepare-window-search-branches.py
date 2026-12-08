"""Reduce conditional and address work in the static predecessor walk."""

from argparse import ArgumentParser
from pathlib import Path


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


PREFIX = """level6-indexed-prefix(links<[u16]:1,_>, input<[u8]>, position<u64>, key<u32>, distance<u64>, attempts<u64>) => (out<u64>) :=
  prior := @PRIOR@
  out := (prefix-readable(input, prior) == key?
    | true => level6-reference-found(distance, attempts)
    | false => (attempts > 1u64?
      | true => (level6-indexed-next(links, prior, distance)?
        | 0u64 => 0u64
        | next => level6-indexed-prefix(links, input, position, key, next, bits/wrapping-sub(attempts, 1u64)))
      | false => 0u64)).

"""


SUFFIX = """level6-indexed-suffix-equals(input<[u8]>, prior<u64>, key<u32>, tail<u64>, tail-key<u32>) => (out<bool>) :=
  out := (prefix-readable(input, bits/wrapping-add(prior, tail)) == tail-key?
    | true => prefix-readable(input, prior) == key
    | false => false).

level6-indexed-suffix(links<[u16]:1,_>, input<[u8]>, position<u64>, key<u32>, tail<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => (out<u64>) :=
  prior := @PRIOR@
  out := (level6-indexed-suffix-equals(input, prior, key, tail, tail-key)?
    | true => level6-reference-found(distance, attempts)
    | false => (attempts > 1u64?
      | true => (level6-indexed-next(links, prior, distance)?
        | 0u64 => 0u64
        | next => level6-indexed-suffix(links, input, position, key, tail, tail-key, next, bits/wrapping-sub(attempts, 1u64)))
      | false => 0u64)).

"""


def make_direct(source, saturating):
    begin = source.index("level6-indexed-prefix(links<")
    end = source.index("// Every eligible ending", begin)
    prior = "bt-saturating-sub(position, distance)" if saturating else "bits/wrapping-sub(position, distance)"
    source = source[:begin] + (PREFIX + SUFFIX).replace("@PRIOR@", prior) + source[end:]
    source = once(source, "level6-indexed-next(links<[u16]:1,_>, position<u64>, distance<u64>) => (out<u64>) :=\n  prior := bits/wrapping-sub(position, distance)",
                  "level6-indexed-next(links<[u16]:1,_>, prior<u64>, distance<u64>) => (out<u64>) :=")
    source = once(source, "level6-indexed-next(links, position, selected)", "level6-indexed-next(links, prior, selected)")
    if saturating:
        source = once(source, "  prior := bits/wrapping-sub(position, selected)\n  width", "  prior := bt-saturating-sub(position, selected)\n  width")
    return source


def complement_gap(source):
    source = once(source, "  kept := (distance < 32768u64? | true => distance | false => 0u64)",
                  "  kept := (distance < 32768u64? | true => bits/wrapping-sub(32768u64, distance) | false => 0u64)")
    source = once(source, """  step := level6-indexed-current(links, prior)
  next := bits/wrapping-add(step, distance)
  out := (step != 0u64 && next < 32768u64? | true => next | false => 0u64).""", """  remaining-window := level6-indexed-current(links, prior)
  next := bits/wrapping-sub(bits/wrapping-add(32768u64, distance), remaining-window)
  out := (distance < remaining-window? | true => next | false => 0u64).""")
    source = once(source, """  distance := (maximum >= 5u64? | true => level6-indexed-current(links, position) | false => 0u64)
  out := (distance != 0u64?""", """  remaining-window := (maximum >= 5u64? | true => level6-indexed-current(links, position) | false => 0u64)
  distance := bits/wrapping-sub(32768u64, remaining-window)
  out := (remaining-window != 0u64?""")
    return source


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--direct-branches", action="store_true")
    cli.add_argument("--complemented-gap", action="store_true")
    cli.add_argument("--saturating-coordinates", action="store_true")
    args = cli.parse_args()
    if args.saturating_coordinates and not args.direct_branches:
        cli.error("Saturating coordinates need the shared predecessor address")
    source = args.origin.read_text()
    if args.direct_branches:
        source = make_direct(source, args.saturating_coordinates)
    if args.complemented_gap:
        source = complement_gap(source)
    args.destination.write_text(source)


if __name__ == "__main__":
    main()
