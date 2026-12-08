"""Use proven distance and cursor bounds in the lazy search."""

from argparse import ArgumentParser
from pathlib import Path


LOOK = """// Predecessor distances increase along a chain. An equal-length
// match cannot replace the pending match when even the nearest
// predecessor is within two bit-length grades. Keep the old early
// stop by never raising the search floor above nice - 1.
level6-medium-distance-probe(history<[u16]:1,75856>, input<[u8]>, at<u64>, maximum<u64>, length<u64>, distance<u64>) => (out<u64>) :=
  node := bt-word16(history[bits/wrapping-add(322u64, bits/and(at, 16383u64))])
  out := (node != 0u64?
    | true => level6-medium-distance-probe-live(history, input, at, maximum, length, distance, node)
    | false => 0u64).

level6-medium-distance-probe-live(history<[u16]:1,75856>, input<[u8]>, at<u64>, maximum<u64>, length<u64>, distance<u64>, node<u64>) => (out<u64>) :=
  nearest := bits/wrapping-sub(bits/wrapping-add(at, 1u64), node)
  equal := bits/shift-left-wrap(nearest, 2u64) >= distance
  old-floor := ((distance <= 4u64 && length != 4u64)? | true => length | false => bits/wrapping-sub(length, 1u64))
  same := (equal? | true => length | false => old-floor)
@STEP@  nice := bt-minimum(maximum, 65u64)
  usable := bt-minimum(raised, bits/wrapping-sub(nice, 1u64))
  floor := (old-floor > usable? | true => old-floor | false => usable)
  out := level6-medium-probe-live(history, input, at, maximum, floor, 17u64, node).

"""


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def medium(source, step):
    before = source.index("level6-medium-lazy(history<")
    end = source.index("<level6-medium-tallied>", before)
    original = source[before:end]
    changed = once(original, """  floor := ((distance <= 4u64 && length != 4u64)? | true => length | false => bits/wrapping-sub(length, 1u64))
  probe := (examine?
    | true => level6-medium-probe-position(history, input, after, bt-minimum(available-next, 258u64), floor, 17u64)""",
        """  probe := (examine?
    | true => level6-medium-distance-probe(history, input, after, bt-minimum(available-next, 258u64), length, distance)""")
    if step:
        token = """  extra := nearest >= bits/shift-left-wrap(distance, 2u64)
  raised := (extra? | true => bits/wrapping-add(length, 1u64) | false => same)
"""
    else:
        token = "  raised := same\n"
    return source[:before] + LOOK.replace("@STEP@", token) + changed + source[end:]


def sliding(source, seek):
    start = source.index("level6-indexed-probe(links<")
    end = source.index("level6-indexed-blocks(input<", start)
    section = source[start:end]
    section = once(section, """  nice := bt-minimum(input-length - position, 65u64)
  floor := ((distance <= 4u64 && length != 4u64)? | true => length | false => length - 1u64)
  next := (length < nice?
    | true => level6-indexed-probe(links, input, position + 1u64, input-length, floor, 17u64)
    | false => {length: 0u64, distance: 0u64})
  defer := level6-reference-prefers-next(length, distance, next.length, next.distance)""",
        """  available := bits/wrapping-sub(input-length, position)
  after := bits/wrapping-add(position, 1u64)
  examine := length < 65u64 && length < available && available >= 6u64
  floor := ((distance <= 4u64 && length != 4u64)? | true => length | false => bits/wrapping-sub(length, 1u64))
  next := (examine?
    | true => level6-indexed-probe(links, input, after, input-length, floor, 17u64)
    | false => {length: 0u64, distance: 0u64})
  delta := bits/wrapping-sub(next.length, length)
  gain := bits/shift-left-wrap(delta, 2u64)
  defer := (next.distance != 0u64?
    | true => bits/wrapping-add(gain, bits/leading-zeros(next.distance)) > bits/wrapping-add(bits/leading-zeros(distance), 2u64)
    | false => false)""")
    section = once(section, "observations + 1u64, position + 1u64, begin, input-length, next.length, next.distance)",
                  "bits/wrapping-add(observations, 1u64), after, begin, input-length, next.length, next.distance)")
    if seek:
        section = once(section, "bt-minimum(input-length - position, 258u64)",
                       "bt-minimum(bits/wrapping-sub(input-length, position), 258u64)")
        section = once(section, "  found := more && (match.length >= minimum)", "  found := match.distance != 0u64")
        section = once(section, "links, position + 1u64, stop, input-length, minimum)", "links, bits/wrapping-add(position, 1u64), stop, input-length, minimum)")
        section = once(section, "  step := ((found.length >= floor)?", "  step := (found.distance != 0u64?")
    return source[:start] + section + source[end:]


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("mode", choices=("medium-equal", "medium-step", "sliding-lazy", "sliding-seek"))
    args = cli.parse_args()
    source = args.origin.read_text()
    if args.mode.startswith("medium-"):
        source = medium(source, args.mode == "medium-step")
    else:
        source = sliding(source, args.mode == "sliding-seek")
    args.destination.write_text(source)


if __name__ == "__main__":
    main()
