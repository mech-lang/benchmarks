"""Skip the nearest lazy candidate when its mismatch is already known."""

from argparse import ArgumentParser
from pathlib import Path


MEDIUM = """// Lookahead starts only when the pending match hit a mismatch before
// its limit. Shifting both positions by one at the same distance
// therefore matches one fewer byte and cannot exceed the floor.
level6-medium-lazy-probe(history<[u16]:1,75856>, input<[u8]>, at<u64>, maximum<u64>, floor<u64>, previous<u64>) => (out<u64>) :=
  head := bt-word16(history[bits/wrapping-add(322u64, bits/and(at, 16383u64))])
  shifted := bits/wrapping-sub(bits/wrapping-add(at, 1u64), previous)
  covered := head == shifted
  older := (covered? | true => bt-word16(history[bits/wrapping-add(321u64, bits/and(head, 65535u64))]) | false => head)
@PREPARE@  out := (node != 0u64?
    | true => level6-medium-probe-live(history, input, at, maximum, floor, attempts, node)
    | false => 0u64).

"""


INDEXED = """// The shifted head cannot improve the floor. Count it against the
// original budget before continuing with its next older predecessor.
level6-indexed-lazy-probe(links<[u16]:1,_>, input<[u8]>, position<u64>, input-length<u64>, floor<u64>, previous<u64>) => (out<level6-match>) :=
  head := level6-indexed-current(links, position)
  covered := head == previous
  prior := bits/wrapping-sub(position, head)
  distance := (covered?
    | true => bits/wrapping-add(head, level6-indexed-current(links, prior))
    | false => head)
  attempts := (covered? | true => 16u64 | false => 17u64)
  maximum := bt-minimum(bits/wrapping-sub(input-length, position), 258u64)
  out := (distance < 32768u64?
    | true => level6-indexed-search(links, input, position, prefix-readable(input, position), distance, attempts, floor, 0u64, maximum, bt-minimum(maximum, 65u64))
    | false => {length: floor, distance: 0u64}).

"""


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def medium(source, last_only):
    setup = ("  node := (older != 0u64? | true => head | false => 0u64)\n  attempts := 17u64\n"
             if last_only else "  node := older\n  attempts := (covered? | true => 16u64 | false => 17u64)\n")
    marker = "level6-medium-lazy(history<"
    source = once(source, marker, MEDIUM.replace("@PREPARE@", setup) + marker)
    return once(source, "level6-medium-probe-position(history, input, after, bt-minimum(available-next, 258u64), floor, 17u64)",
                "level6-medium-lazy-probe(history, input, after, bt-minimum(available-next, 258u64), floor, distance)")


def indexed(source):
    marker = "level6-indexed-lazy(input<"
    source = once(source, marker, INDEXED + marker)
    return once(source, "level6-indexed-probe(links, input, after, input-length, floor, 17u64)",
                "level6-indexed-lazy-probe(links, input, after, input-length, floor, distance)")


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("mode", choices=("medium", "medium-last", "indexed", "both"))
    args = cli.parse_args()
    source = args.origin.read_text()
    if args.mode != "indexed":
        source = medium(source, args.mode == "medium-last")
    if args.mode in ("indexed", "both"):
        source = indexed(source)
    args.destination.write_text(source)


if __name__ == "__main__":
    main()
