"""Build the same medium predecessor row with contiguous forward stores."""

from argparse import ArgumentParser
from pathlib import Path


FORWARD = """// Keep the newest ordinal for each original hash. Forward traversal
// writes the predecessor cells in source order. Adjacent input keys
// still update their bucket heads in order when hashes collide.
level6-medium-forward-head(word<u64>) => (out<u64>) :=
  out := bits/wrapping-add(10321u64, bits/and(level6-medium-hash(word), 65535u64)).

level6-medium-forward-key(history<[u16]:1,75856>, position<u64>, key<u64>) => (out<[u16]:1,75856>) :=
  head := level6-medium-forward-head(key)
  prior := history[head]
  ~next := history
  next[head] = bt-narrow16(bits/wrapping-add(position, 1u64))
  next[bits/wrapping-add(322u64, bits/and(position, 16383u64))] = prior
  out := next.

level6-medium-forward-group(history<[u16]:1,75856>, position<u64>, word<u64>) => (out<[u16]:1,75856>) :=
  a := level6-medium-forward-head(word)
  b := level6-medium-forward-head(bits/shift-right-wrap(word, 8u64))
  c := level6-medium-forward-head(bits/shift-right-wrap(word, 16u64))
  d := level6-medium-forward-head(bits/shift-right-wrap(word, 24u64))
  ~next := history
  prior-a := next[a]
  next[a] = bt-narrow16(bits/wrapping-add(position, 1u64))
  prior-b := next[b]
  next[b] = bt-narrow16(bits/wrapping-add(position, 2u64))
  prior-c := next[c]
  next[c] = bt-narrow16(bits/wrapping-add(position, 3u64))
  prior-d := next[d]
  next[d] = bt-narrow16(bits/wrapping-add(position, 4u64))
  base := bits/wrapping-add(322u64, bits/and(position, 16383u64))
  next[base] = prior-a
  next[bits/wrapping-add(base, 1u64)] = prior-b
  next[bits/wrapping-add(base, 2u64)] = prior-c
  next[bits/wrapping-add(base, 3u64)] = prior-d
  out := next.

level6-medium-forward-tail(history<[u16]:1,75856>, input<[u8]>, at<u64>, stop<u64>) => (out<[u16]:1,75856>) :=
  history-span! := sequence/length(history) >= 75856u64
  out := (at < stop?
    | true => level6-medium-forward-tail(level6-medium-forward-key(history, at, bt-word32(prefix-readable(input, at))), input, bits/wrapping-add(at, 1u64), stop)
    | false => history).

level6-medium-forward-index(history<[u16]:1,75856>, input<[u8]>, at<u64>, stop<u64>) => (out<[u16]:1,75856>) :=
  history-span! := sequence/length(history) >= 75856u64
  after := bits/wrapping-add(at, 4u64)
  out := (after < stop?
    | true => level6-medium-forward-index(level6-medium-forward-group(history, at, word-readable(input, at)), input, after, stop)
    | false => level6-medium-forward-tail(history, input, at, stop)).

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index("// The row stores 320 tallies")
    end = source.index("level6-medium-increment(history<", start)
    hash_start = source.index("level6-medium-hash(key<", start)
    hash_stop = source.index("level6-medium-reverse-word(history<", hash_start)
    source = source[:start] + source[hash_start:hash_stop] + FORWARD + source[end:]
    old = """  final-key := length - 4u64
  started := level6-medium-reverse-key(initial, final-key, prefix-readable(input, final-key))
  indexed := level6-medium-reverse-index(started, input, final-key)"""
    assert source.count(old) == 1
    source = source.replace(old, """  started := level6-medium-forward-key(initial, 0u64, 0u64)
  indexed := level6-medium-forward-index(started, input, 1u64, length - 3u64)""")
    args.destination.write_text(source)


if __name__ == "__main__":
    main()
