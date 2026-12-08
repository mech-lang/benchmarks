"""Keep exact hash chains in a smaller table used only while indexing."""

from argparse import ArgumentParser
from pathlib import Path


INDEX = """// Hashes still identify the original 65,536 predecessor chains.
// These 16,384 cells are just a compact map from a hash to its latest
// ordinal. At most 9,996 different keys can be inserted, so a missing
// key always reaches an empty cell within one traversal of the table.
// A cell uses one halfword for its hash and one for its ordinal.
level6-medium-find-bucket(history<[u16]:1,43088>, hash<u64>, cursor<u64>, left<u64>) => (out<u64>) :=
  history-span! := sequence/length(history) >= 43088u64
  slot := bits/wrapping-add(10321u64, bits/wrapping-mul(bits/and(cursor, 16383u64), 2u64))
  ordinal := bt-word16(history[slot])
  key := (ordinal != 0u64? | true => bt-word16(history[bits/wrapping-add(slot, 1u64)]) | false => hash)
  out := (key == hash?
    | true => bits/or(bits/shift-left-wrap(ordinal, 16u64), slot)
    | false => (left > 1u64?
      | true => level6-medium-find-bucket(history, hash, bits/wrapping-add(cursor, 1u64), bits/wrapping-sub(left, 1u64))
      | false => 0u64)).

level6-medium-reverse-insert(history<[u16]:1,43088>, position<u64>, bucket<u64>) => (out<[u16]:1,43088>) :=
  entry := level6-medium-find-bucket(history, bucket, bucket, 16384u64)
  head := bits/and(entry, 65535u64)
  available! := head != 0u64
  successor := bits/shift-right-wrap(entry, 16u64)
  ordinal := bt-narrow16(bits/wrapping-add(position, 1u64))
  ~indexed := history
  indexed[head] = ordinal
  indexed[bits/wrapping-add(head, 1u64)] = bt-narrow16(bucket)
  indexed[bits/wrapping-add(321u64, bits/and(successor, 16383u64))] = ordinal
  out := indexed.

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index("// One contiguous input below 10,000 bytes")
    end = source.index("// A distance occupies one halfword.", start)
    body = source[start:end]
    begin = body.index("// The row stores 320 tallies")
    stop = body.index("level6-medium-hash(key<", begin)
    body = body[:begin] + INDEX + body[stop:]
    body = body.replace("75856", "43088").replace("75855u64", "43087u64")
    for name in ("node", "ordinal"):
        body = body.replace(f"wrapping-add(321u64, bits/and({name}, 65535u64))",
                            f"wrapping-add(321u64, bits/and({name}, 16383u64))")
    args.destination.write_text(source[:start] + body + source[end:])


if __name__ == "__main__":
    main()
