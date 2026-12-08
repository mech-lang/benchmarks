"""Use the existing bounded match floor when deciding whether to defer."""

from argparse import ArgumentParser
from pathlib import Path


PREFERENCE = """// The lookahead search receives a floor of length - 1 or length.
// A result with nonzero distance has exceeded that floor, so its
// length delta is nonnegative and bounded by the DEFLATE match limit.
level6-medium-prefers-next(length<u64>, distance<u64>, probe<u64>) => (out<bool>) :=
  next-distance := bits/and(probe, 65535u64)
  delta := bits/wrapping-sub(bits/shift-right-wrap(probe, 16u64), length)
  gain := bits/shift-left-wrap(delta, 2u64)
  out := (next-distance != 0u64?
    | true => bits/wrapping-add(gain, bits/leading-zeros(next-distance)) > bits/wrapping-add(bits/leading-zeros(distance), 2u64)
    | false => false).

"""


def once(source, before, after):
    assert source.count(before) == 1, before
    return source.replace(before, after)


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("origin", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-medium-seek(history<")
    stop = source.index("level6-medium-empty-history()", start)
    body = source[start:stop]
    body = once(body, """  available := end - position
  look := length < bt-minimum(available, 65u64)
  available-next := bits/wrapping-sub(available, 1u64)
  examine := look && available-next >= 5u64
  floor := ((distance <= 4u64 && length != 4u64)? | true => length | false => length - 1u64)
  probe := (examine?
    | true => level6-medium-probe-position(history, input, position + 1u64, bt-minimum(available-next, 258u64), floor, 17u64)
    | false => 0u64)
  next-length := bits/shift-right-wrap(probe, 16u64)
  next-distance := bits/and(probe, 65535u64)
  defer := level6-reference-prefers-next(length, distance, next-length, next-distance)""",
        """  available := bits/wrapping-sub(end, position)
  examine := length < 65u64 && length < available && available >= 6u64
  after := bits/wrapping-add(position, 1u64)
  available-next := bits/wrapping-sub(available, 1u64)
  floor := ((distance <= 4u64 && length != 4u64)? | true => length | false => bits/wrapping-sub(length, 1u64))
  probe := (examine?
    | true => level6-medium-probe-position(history, input, after, bt-minimum(available-next, 258u64), floor, 17u64)
    | false => 0u64)
  defer := level6-medium-prefers-next(length, distance, probe)""")
    body = once(body, "level6-medium-lazy(level6-medium-increment(history, byte-readable(input, position)), input, position + 1u64",
                "level6-medium-lazy(level6-medium-increment(history, byte-readable(input, position)), input, after")
    body = once(body, "available := end - position", "available := bits/wrapping-sub(end, position)")
    body = once(body, "input, position + 1u64, end, minimum)", "input, bits/wrapping-add(position, 1u64), end, minimum)")
    body = once(body, "stop := picked.position + length", "stop := bits/wrapping-add(picked.position, length)")
    # A parse iteration only advances to a match end in the admitted input.
    # A search miss advances by one only while at least five bytes remain.
    args.destination.write_text(source[:start] + PREFERENCE + body + source[stop:])


if __name__ == "__main__":
    main()
