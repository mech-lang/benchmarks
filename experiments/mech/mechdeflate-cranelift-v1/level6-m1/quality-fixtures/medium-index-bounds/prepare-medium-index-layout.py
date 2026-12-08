"""Keep the same predecessor chains while simplifying index construction."""

from argparse import ArgumentParser
from pathlib import Path


FORWARD = """// Ordinal zero has no predecessor. This layout leaves its cell unused.
level6-medium-forward-insert(history<[u16]:1,75856>, position<u64>, bucket<u64>) => (out<[u16]:1,75856>) :=
  previous := history[bucket]
  ~indexed := history
  indexed[bucket] = bt-narrow16(bits/wrapping-add(position, 1u64))
  indexed[bits/wrapping-add(65538u64, position)] = previous
  out := indexed.

level6-medium-forward-key(history<[u16]:1,75856>, position<u64>, key<u32>) => (out<[u16]:1,75856>) :=
  bucket := bits/wrapping-add(lz-hash(key, 16u64), 1u64)
  out := level6-medium-forward-insert(history, position, bucket).

level6-medium-forward-four(history<[u16]:1,75856>, position<u64>, word<u64>) => (out<[u16]:1,75856>) :=
  first := level6-medium-forward-key(history, position, bt-narrow32(word))
  second := level6-medium-forward-key(first, bits/wrapping-add(position, 1u64), bt-narrow32(bits/shift-right-wrap(word, 8u64)))
  third := level6-medium-forward-key(second, bits/wrapping-add(position, 2u64), bt-narrow32(bits/shift-right-wrap(word, 16u64)))
  out := level6-medium-forward-key(third, bits/wrapping-add(position, 3u64), bt-narrow32(bits/shift-right-wrap(word, 24u64))).

level6-medium-forward-tail(history<[u16]:1,75856>, input<[u8]>, position<u64>, stop<u64>) => (out<[u16]:1,75856>) :=
  out := (position < stop?
    | true => level6-medium-forward-tail(level6-medium-forward-key(history, position, prefix-readable(input, position)), input, bits/wrapping-add(position, 1u64), stop)
    | false => history).

level6-medium-forward-index(history<[u16]:1,75856>, input<[u8]>, position<u64>, stop<u64>) => (out<[u16]:1,75856>) :=
  group := bits/wrapping-add(position, 4u64) < stop
  out := (group?
    | true => level6-medium-forward-index(level6-medium-forward-four(history, position, word-readable(input, position)), input, bits/wrapping-add(position, 4u64), stop)
    | false => level6-medium-forward-tail(history, input, position, stop)).

"""


def once(text, before, after):
    assert text.count(before) == 1, before
    return text.replace(before, after)


def change_reverse(section, split_tail):
    section = once(section, """// The backward scan leaves the first ordinal at each bucket. At any
// parse position a word has been indexed before it exactly when that
// ordinal lies within the already processed prefix.
// Ordinal 10,000 is above every position in the bounded block.""",
        """// After the 65,536 bucket heads, reserve a cell for ordinal zero.
// An empty bucket can write to that cell without a branch. Only the
// positive-ordinal cells are read during the parse.""")
    section = once(section, """  slot := (successor != 0u64? | true => successor | false => 10000u64)
  indexed[bits/wrapping-add(65537u64, slot)]""",
        """  indexed[bits/wrapping-add(65537u64, successor)]""")
    if not split_tail:
        return section
    start = section.index("level6-medium-reverse-index(history<")
    stop = section.index("level6-medium-increment(history<", start)
    return section[:start] + """level6-medium-reverse-tail(history<[u16]:1,75856>, input<[u8]>, stop<u64>) => (out<[u16]:1,75856>) :=
  position := bits/wrapping-sub(stop, 1u64)
  out := (stop > 1u64?
    | true => level6-medium-reverse-tail(level6-medium-reverse-key(history, position, prefix-readable(input, position)), input, position)
    | false => level6-medium-reverse-insert(history, 0u64, 1u64)).

level6-medium-reverse-index(history<[u16]:1,75856>, input<[u8]>, stop<u64>) => (out<[u16]:1,75856>) :=
  position := bits/wrapping-sub(stop, 4u64)
  out := (stop >= 5u64?
    | true => level6-medium-reverse-index(level6-medium-reverse-four(history, position, word-readable(input, position)), input, position)
    | false => level6-medium-reverse-tail(history, input, stop)).

""" + section[stop:]


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("layout", choices=("reverse", "reverse-tail", "forward"))
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index("// One contiguous input below 10,000 bytes")
    stop = source.index("// A distance occupies one halfword.", start)
    section = source[start:stop]
    # Update ordinal and zero-based position references in that order by
    # shifting the existing position offsets before touching ordinal offsets.
    section = section.replace("wrapping-add(65537u64,", "wrapping-add(65538u64,")
    section = section.replace("wrapping-add(65536u64,", "wrapping-add(65537u64,")
    if args.layout == "forward":
        index = section.index("// The backward scan")
        end = section.index("level6-medium-increment(history<", index)
        section = section[:index] + FORWARD + section[end:]
        section = once(section, """  final-key := length - 4u64
  started := level6-medium-reverse-key(initial, final-key, prefix-readable(input, final-key))
  indexed := level6-medium-reverse-index(started, input, final-key)""",
            """  started := level6-medium-forward-insert(initial, 0u64, 1u64)
  indexed := level6-medium-forward-index(started, input, 1u64, length - 3u64)""")
    else:
        section = change_reverse(section, args.layout == "reverse-tail")
    args.destination.write_text(source[:start] + section + source[stop:])


if __name__ == "__main__":
    main()
