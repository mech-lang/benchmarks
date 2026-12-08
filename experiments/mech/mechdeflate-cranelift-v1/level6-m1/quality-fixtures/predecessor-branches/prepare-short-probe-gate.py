"""Skip short candidate scoring when the first dictionary bucket is empty."""

from argparse import ArgumentParser
from pathlib import Path


WIDE = """level6-short-probe-wide-key(input<[u8]>, heads<[u16]:1,8512>, position<u64>, maximum<u64>, key<u64>, count-miss<bool>) => (out<level6-short-probe>) :=
  (short, long) := level6-short-probe-slots(key)
  first := bt-word16(heads[short])
  word := (first != 0u64?
    | true => level6-short-choose-wide(input, heads, position, maximum, key, first, long)
    | false => 2047u64)
  indexed := level6-short-probe-insert(heads, short, long, position)
  miss := count-miss && bits/shift-right-wrap(word, 32u64) == 0u64
  tallied := (miss? | true => level6-short-increment(indexed, bits/and(key, 255u64)) | false => indexed)
  out := {heads: tallied, word: word}.

level6-short-choose-wide(input<[u8]>, heads<[u16]:1,8512>, position<u64>, maximum<u64>, key<u64>, first<u64>, long<u64>) => (out<u64>) :=
  last := bt-word16(heads[long])
  left := level6-short-wide-candidate(input, position, key, first, maximum)
  out := ((last != 0u64 && last != first)?
    | true => level6-short-cache-better(left, level6-short-wide-candidate(input, position, key, last, maximum))
    | false => left).

"""


SHIFTED = """level6-short-lookahead-shifted(input<[u8]>, heads<[u16]:1,8512>, at<u64>, end<u64>, key<u64>) => (out<level6-short-probe>) :=
  (short, long) := level6-short-probe-slots(key)
  first := bt-word16(heads[short])
  word := (first != 0u64?
    | true => level6-short-choose-shifted(input, heads, at, bt-minimum(258u64, end - at), key, first, long)
    | false => 2047u64)
  out := {heads: level6-short-probe-insert(heads, short, long, at), word: word}.

level6-short-choose-shifted(input<[u8]>, heads<[u16]:1,8512>, position<u64>, maximum<u64>, key<u64>, first<u64>, long<u64>) => (out<u64>) :=
  last := bt-word16(heads[long])
  left := level6-short-lookahead-candidate(input, position, key, first, maximum)
  out := ((last != 0u64 && last != first)?
    | true => level6-short-cache-better(left, level6-short-lookahead-candidate(input, position, key, last, maximum))
    | false => left).

"""


def replace_function(source, first_name, next_name, body):
    start = source.index(first_name + "(input<")
    end = source.index(next_name + "(input<", start)
    return source[:start] + body + source[end:]


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--shifted", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    source = replace_function(source, "level6-short-probe-wide-key", "level6-short-probe-at", WIDE)
    if args.shifted:
        source = replace_function(source, "level6-short-lookahead-shifted", "level6-short-lookahead-packed", SHIFTED)
    args.destination.write_text(source)


if __name__ == "__main__":
    main()
