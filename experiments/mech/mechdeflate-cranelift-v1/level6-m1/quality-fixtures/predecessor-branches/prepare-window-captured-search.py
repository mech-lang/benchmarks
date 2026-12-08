"""Keep the input and index as read-only captures of the match-search state."""

from argparse import ArgumentParser
from pathlib import Path


TESTS = """level6-indexed-prefix-equals(input<[u8]>, position<u64>, key<u32>, distance<u64>) => (out<bool>) :=
  prior := bits/wrapping-sub(position, distance)
  out := prefix-readable(input, prior) == key.

level6-indexed-both-equal(input<[u8]>, position<u64>, key<u32>, tail<u64>, tail-key<u32>, distance<u64>) => (out<bool>) :=
  prior := bits/wrapping-sub(position, distance)
  out := (prefix-readable(input, bits/wrapping-add(prior, tail)) == tail-key?
    | true => prefix-readable(input, prior) == key
    | false => false).

"""


SPLIT = """#IndexedPrefixCandidates(links<[u16]:1,_>, input<[u8]>, position<u64>, key<u32>, distance<u64>, attempts<u64>) => <u64>
  | :Test(distance<u64>, attempts<u64>)
  | :Done(result<u64>).
#IndexedPrefixCandidates(links, input, position, key, distance, attempts) -> :Test(distance, attempts)
  :Test(distance, attempts)
    | distance == 0u64 -> :Done(0u64)
    | level6-indexed-prefix-equals(input, position, key, distance) -> :Done(level6-reference-found(distance, attempts))
    | attempts <= 1u64 -> :Done(0u64)
    | * -> :Test(level6-indexed-next(links, position, distance), bits/wrapping-sub(attempts, 1u64))
  :Done(result) => result.

#IndexedSuffixCandidates(links<[u16]:1,_>, input<[u8]>, position<u64>, key<u32>, tail<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => <u64>
  | :Test(distance<u64>, attempts<u64>)
  | :Done(result<u64>).
#IndexedSuffixCandidates(links, input, position, key, tail, tail-key, distance, attempts) -> :Test(distance, attempts)
  :Test(distance, attempts)
    | distance == 0u64 -> :Done(0u64)
    | level6-indexed-both-equal(input, position, key, tail, tail-key, distance) -> :Done(level6-reference-found(distance, attempts))
    | attempts <= 1u64 -> :Done(0u64)
    | * -> :Test(level6-indexed-next(links, position, distance), bits/wrapping-sub(attempts, 1u64))
  :Done(result) => result.

level6-indexed-prefix(links<[u16]:1,_>, input<[u8]>, position<u64>, key<u32>, distance<u64>, attempts<u64>) => (out<u64>) :=
  out := #IndexedPrefixCandidates(links, input, position, key, distance, attempts).

level6-indexed-suffix(links<[u16]:1,_>, input<[u8]>, position<u64>, key<u32>, tail<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => (out<u64>) :=
  out := #IndexedSuffixCandidates(links, input, position, key, tail, tail-key, distance, attempts).

"""


MERGED = """level6-indexed-candidate-equals(input<[u8]>, position<u64>, key<u32>, tail<u64>, tail-key<u32>, distance<u64>) => (out<bool>) :=
  out := (tail != 0u64?
    | true => level6-indexed-both-equal(input, position, key, tail, tail-key, distance)
    | false => level6-indexed-prefix-equals(input, position, key, distance)).

// Prepare a suffix bound only after the current best length changes.
// Failed predecessors only advance the distance and the search budget.
#IndexedBestMatch(links<[u16]:1,_>, input<[u8]>, position<u64>, key<u32>, maximum<u64>, nice<u64>, distance<u64>, attempts<u64>, best<u64>, offset<u64>) => <level6-match>
  | :Prepare(distance<u64>, attempts<u64>, best<u64>, offset<u64>)
  | :Check(distance<u64>, attempts<u64>, best<u64>, offset<u64>, tail<u64>, tail-key<u32>)
  | :Measured(distance<u64>, attempts<u64>, best<u64>, offset<u64>, tail<u64>, tail-key<u32>, width<u64>)
  | :Done(best<u64>, offset<u64>).
#IndexedBestMatch(links, input, position, key, maximum, nice, distance, attempts, best, offset) -> :Prepare(distance, attempts, best, offset)
  :Prepare(distance, attempts, best, offset)
    | distance == 0u64 || best >= nice -> :Done(best, offset)
    | * -> {
        tail := bt-saturating-sub(best, 3u64)
        at := bits/wrapping-add(position, tail)
        present := (tail == 0u64? | true => true | false => level6-indexed-current(links, at) != 0u64)
        tail-key := (tail != 0u64 && present? | true => prefix-readable(input, at) | false => 0u32)
        next := (present? | true => distance | false => 0u64)
      } -> :Check(next, attempts, best, offset, tail, tail-key)
  :Check(distance, attempts, best, offset, tail, tail-key)
    | distance == 0u64 -> :Done(best, offset)
    | level6-indexed-candidate-equals(input, position, key, tail, tail-key, distance) -> {
        width := extend-length(input, position, bits/wrapping-sub(position, distance), 4u64, maximum)
      } -> :Measured(distance, attempts, best, offset, tail, tail-key, width)
    | attempts <= 1u64 -> :Done(best, offset)
    | * -> :Check(level6-indexed-next(links, position, distance), bits/wrapping-sub(attempts, 1u64), best, offset, tail, tail-key)
  :Measured(distance, attempts, best, offset, tail, tail-key, width)
    | width >= nice -> :Done(width, distance)
    | attempts <= 1u64 -> {
        improved := width > best
        result := (improved? | true => width | false => best)
        chosen := (improved? | true => distance | false => offset)
      } -> :Done(result, chosen)
    | width > best -> :Prepare(level6-indexed-next(links, position, distance), bits/wrapping-sub(attempts, 1u64), width, distance)
    | * -> :Check(level6-indexed-next(links, position, distance), bits/wrapping-sub(attempts, 1u64), best, offset, tail, tail-key)
  :Done(best, offset) => {length: best, distance: offset}.

level6-indexed-search(links<[u16]:1,_>, input<[u8]>, position<u64>, key<u32>, distance<u64>, attempts<u64>, best<u64>, offset<u64>, maximum<u64>, nice<u64>) => (out<level6-match>) :=
  out := #IndexedBestMatch(links, input, position, key, maximum, nice, distance, attempts, best, offset).

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--merged", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-indexed-prefix(links<")
    marker = "level6-indexed-probe(links<" if args.merged else "// Every eligible ending"
    end = source.index(marker, start)
    fragment = TESTS + (MERGED if args.merged else SPLIT)
    args.destination.write_text(source[:start] + fragment + source[end:])


if __name__ == "__main__":
    main()
