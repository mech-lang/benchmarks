"""Keep the immutable predecessor scan separate from literal tally writes."""

from argparse import ArgumentParser
from pathlib import Path


SCALAR = """<level6-medium-found> := <{position<u64> word<u64>}>

level6-medium-seek(history<[u16]:1,75856>, input<[u8]>, position<u64>, end<u64>, minimum<u64>) => (out<level6-medium-found>) :=
  available := end - position
  more := available >= 5u64
  probe := (more?
    | true => level6-medium-probe-position(history, input, position, bt-minimum(available, 258u64), minimum - 1u64, 35u64)
    | false => 0u64)
  missed := more && bits/and(probe, 65535u64) == 0u64
  out := (missed?
    | true => level6-medium-seek(history, input, position + 1u64, end, minimum)
    | false => {position: (more? | true => position | false => end), word: probe}).

"""


PACKED = """<level6-medium-found> := <{position<u64> word<u64>}>

// A zero entry has no prior member of its bucket. The next four
// positions can be skipped up to the first nonzero predecessor.
level6-medium-link-word(history<[u16]:1,75856>, at<u64>) => (out<u64>) :=
  a := bt-word16(history[at])
  b := bt-word16(history[bits/wrapping-add(at, 1u64)])
  c := bt-word16(history[bits/wrapping-add(at, 2u64)])
  d := bt-word16(history[bits/wrapping-add(at, 3u64)])
  out := bits/or(bits/or(a, bits/shift-left-wrap(b, 16u64)), bits/or(bits/shift-left-wrap(c, 32u64), bits/shift-left-wrap(d, 48u64))).

level6-medium-seek(history<[u16]:1,75856>, input<[u8]>, position<u64>, end<u64>, minimum<u64>) => (out<level6-medium-found>) :=
  available := end - position
  more := available >= 5u64
  wide := available >= 8u64
  links := (wide? | true => level6-medium-link-word(history, bits/wrapping-add(65537u64, position)) | false => 1u64)
  skip := bits/shift-right-wrap(bits/trailing-zeros(links), 4u64)
  at := bits/wrapping-add(position, skip)
  search := more && links != 0u64
  probe := (search?
    | true => level6-medium-probe-position(history, input, at, bt-minimum(end - at, 258u64), minimum - 1u64, 35u64)
    | false => 0u64)
  missed := more && bits/and(probe, 65535u64) == 0u64
  next := bits/wrapping-add(at, (search? | true => 1u64 | false => 0u64))
  out := (missed?
    | true => level6-medium-seek(history, input, next, end, minimum)
    | false => {position: (more? | true => at | false => end), word: probe}).

"""


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--packed", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    begin = source.index("level6-medium-seek(history<")
    end = source.index("level6-medium-lazy(history<", begin)
    source = source[:begin] + (PACKED if args.packed else SCALAR) + source[end:]
    source = once(source, """  more := bits/and(found.word, 65535u64) != 0u64
  picked := (more? | true => level6-medium-lazy(found.history, input, found.position, end, found.word) | false => found)""", """  more := bits/and(found.word, 65535u64) != 0u64
  counted := level6-medium-tally-tail(history, input, position, found.position)
  picked := (more?
    | true => level6-medium-lazy(counted, input, found.position, end, found.word)
    | false => {history: counted, position: found.position, word: found.word})""")
    args.destination.write_text(source)


if __name__ == "__main__":
    main()
