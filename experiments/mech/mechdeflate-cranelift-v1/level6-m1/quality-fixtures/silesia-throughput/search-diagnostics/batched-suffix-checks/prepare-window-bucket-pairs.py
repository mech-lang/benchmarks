"""Keep two predecessor positions in each four-byte bucket and link record."""

from argparse import ArgumentParser
from pathlib import Path


INDEX = """// The head stores the two newest positions in a bucket. Both are
// at or before the current ordinal in the same rebased window, so
// subtracting the packed words gives two distances without a borrow.
level6-window-index-key(heads<[u32]:1,98304>, links<[u32]:1,98304>, position<u64>, key<u64>) => (out<level6-window-rows>) :=
  head4 := level6-window-head4(key)
  head3 := level6-window-head3(key)
  ordinal := bits/wrapping-add(32768u64, bits/and(position, 32767u64))
  previous4 := bt-word32(heads[head4])
  previous3 := bt-word32(heads[head3])
  ~indexed := heads
  indexed[head4] = bt-narrow32(bits/or(bits/shift-left-wrap(previous4, 16u64), ordinal))
  indexed[head3] = bt-narrow32(ordinal)
  ~distances := links
  both := bits/wrapping-mul(ordinal, 65537u64)
  distances[level6-window-slot4(position)] = bt-narrow32(bits/wrapping-sub(both, previous4))
  distances[level6-window-slot3(position)] = bt-narrow32(bits/wrapping-sub(ordinal, previous3))
  out := {heads: indexed, links: distances}.

// The high bit of each lane marks positions from the epoch being
// retired. Clearing it subtracts 32768. Older positions become zero.
level6-window-rebase-pair(entry<u32>) => (out<u32>) :=
  word := bt-word32(entry)
  high := bits/and(word, 2147516416u64)
  keep := bits/wrapping-sub(high, bits/shift-right-wrap(high, 15u64))
  out := bt-narrow32(bits/and(word, keep)).

"""


SUFFIX = """// A successful match retains the original position order and budget.
// A missed pair continues from the older link in the same record.
#WindowSuffix(links<[u32]:1,98304>, input<[u8]>, position<u64>, key<u32>, tail<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => <u64>
  | :Read(distance<u64>, attempts<u64>)
  | :First(distance<u64>, attempts<u64>, prior<u64>, entry<u64>, ending<u32>)
  | :Second(distance<u64>, attempts<u64>, older<u64>)
  | :Choose(distance<u64>, attempts<u64>, older<u64>, prior<u64>, ending<u32>)
  | :Done(word<u64>).
#WindowSuffix(links, input, position, key, tail, tail-key, distance, attempts) -> :Read(distance, attempts)
  :Read(distance, attempts)
    | distance == 0u64 || distance >= 32768u64 -> :Done(0u64)
    | * -> {
        prior := bits/wrapping-sub(position, distance)
        entry := level6-window-read-pair(links, prior)
        ending := prefix-readable(input, bits/wrapping-add(prior, tail))
      } -> :First(distance, attempts, prior, entry, ending)
  :First(distance, attempts, prior, entry, ending)
    | level6-window-compares-prefix(input, prior, key, tail-key, ending) -> :Done(level6-reference-found(distance, attempts))
    | attempts <= 1u64 -> :Done(0u64)
    | * -> {
        second := bits/wrapping-add(distance, bits/and(entry, 65535u64))
        older := bits/wrapping-add(distance, bits/shift-right-wrap(entry, 16u64))
      } -> :Second(second, bits/wrapping-sub(attempts, 1u64), older)
  :Second(distance, attempts, older)
    | distance >= 32768u64 -> :Done(0u64)
    | * -> {
        prior := bits/wrapping-sub(position, distance)
        ending := prefix-readable(input, bits/wrapping-add(prior, tail))
      } -> :Choose(distance, attempts, older, prior, ending)
  :Choose(distance, attempts, older, prior, ending)
    | level6-window-compares-prefix(input, prior, key, tail-key, ending) -> :Done(level6-reference-found(distance, attempts))
    | attempts <= 1u64 -> :Done(0u64)
    | * -> :Read(older, bits/wrapping-sub(attempts, 1u64))
  :Done(word) => word.

"""


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def transform(source, scalar_walk):
    source = source.replace("<[u16]:1,98304>", "<[u32]:1,98304>")
    source = once(source, "out := [0u16 | i <- 0u64..=98303u64].",
                  "out := [0u32 | i <- 0u64..=98303u64].")
    source = once(source, "true => 32768u16 | false => 0u16",
                  "true => 32768u32 | false => 0u32")
    source = once(source, "  out := {heads: heads, links: level6-window-zero-row(), through: through}.",
                  """  ~links := level6-window-zero-row()
  links[1u64] = 2147516416u32
  out := {heads: heads, links: links, through: through}.""")
    start = source.index("level6-window-index-key(heads<")
    end = source.index("level6-window-index-group(heads<", start)
    source = source[:start] + INDEX + source[end:]
    source = once(source, "true => rebase-node(head-row)", "true => level6-window-rebase-pair(head-row)")
    source = once(source,
                  """level6-window-current(links<[u32]:1,98304>, position<u64>) => (out<u64>) :=
  out := bt-word16(links[level6-window-slot4(position)]).""",
                  """level6-window-read-pair(links<[u32]:1,98304>, position<u64>) => (out<u64>) :=
  out := bt-word32(links[level6-window-slot4(position)]).

level6-window-current(links<[u32]:1,98304>, position<u64>) => (out<u64>) :=
  out := bits/and(level6-window-read-pair(links, position), 65535u64).""")
    source = once(source, "bt-word16(link-row[level6-window-slot3(position)])",
                  "bt-word32(link-row[level6-window-slot3(position)])")
    if scalar_walk:
        return source

    start = source.index("#WindowSuffix(links<")
    end = source.index("level6-window-prefix(links<", start)
    return source[:start] + SUFFIX + source[end:]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--scalar-walk", action="store_true")
    args = parser.parse_args()
    args.output.write_text(transform(args.input.read_text(), args.scalar_walk))


if __name__ == "__main__":
    main()
