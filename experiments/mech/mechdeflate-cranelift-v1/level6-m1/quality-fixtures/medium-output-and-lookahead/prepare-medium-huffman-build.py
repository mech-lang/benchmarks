"""Reduce bounded-block Huffman workspace and tree-construction work."""

from argparse import ArgumentParser
from pathlib import Path
import re


SINGLE_COUNTS = """level6-medium-pack-tallies(heads<[u16]:1,75856>, freq-start<u64>, n<u64>, sym<u64>, words<[u32]>, used<u64>) => (out<([u32],u64)>) :=
  heads-span! := sequence/length(heads) >= 75856u64
  more := sym < n
  slot := bits/wrapping-add(1u64, bits/and(bits/wrapping-add(freq-start, sym), 511u64))
  count := (more? | true => bt-word16(heads[slot]) | false => 0u64)
  key := bt-narrow32(bits/or(bits/shift-left-wrap(count, 10u64), sym))
  next := (count != 0u64? | true => huff-set32(words, used, key) | false => words)
  used-next := (count != 0u64? | true => bits/wrapping-add(used, 1u64) | false => used)
  out := (more?
    | true => level6-medium-pack-tallies(heads, freq-start, n, bits/wrapping-add(sym, 1u64), next, used-next)
    | false => (next, used)).

"""


TREE = """// The bucket workspace contains at most 288 sorted leaves. Slots
// above the last leaf are available for safe lookahead, and each merge
// follows the same leaf-first tie rule as the reference tree.
<level6-medium-tree-merge> := <{row<[u32]:1,672> leaf<u64> branch<u64>}>

level6-medium-tree-cell(at<u64>) => (out<u64>) :=
  out := bits/wrapping-add(1u64, bits/and(at, 511u64)).

level6-medium-tree-data(row<[u32]:1,672>, at<u64>) => (out<u64>) :=
  out := bt-word32(row[level6-medium-tree-cell(at)]).

level6-medium-tree-parent(row<[u32]:1,672>, at<u64>, parent<u64>, entry<u64>) => (out<[u32]:1,672>) :=
  ~next := row
  next[level6-medium-tree-cell(at)] = bt-narrow32(bits/or(parent, bits/and(entry, 1023u64)))
  out := next.

level6-medium-tree-leaves(row<[u32]:1,672>, leaf<u64>, branch<u64>, built<u64>, frequency<u64>, second<u64>, symbol<u64>) => (out<level6-medium-tree-merge>) :=
  ~next := row
  next[level6-medium-tree-cell(built)] = bt-narrow32(bits/or(bits/wrapping-add(frequency, second), symbol))
  out := {row: next, leaf: bits/wrapping-add(leaf, 2u64), branch: branch}.

level6-medium-tree-with-branch(row<[u32]:1,672>, leaf<u64>, branch<u64>, built<u64>, leaf-frequency<u64>, branch-frequency<u64>, first<u64>, second<u64>, symbol<u64>, both<bool>) => (out<level6-medium-tree-merge>) :=
  parent := bits/shift-left-wrap(built, 10u64)
  next-branch := bits/wrapping-add(branch, 1u64)
  sibling := (both? | true => bits/and(second, 4294966272u64) | false => leaf-frequency)
  frequency := bits/wrapping-add(branch-frequency, sibling)
  ~next := level6-medium-tree-parent(row, branch, parent, first)
  next[level6-medium-tree-cell(built)] = bt-narrow32(bits/or(frequency, symbol))
  merged := (both? | true => level6-medium-tree-parent(next, next-branch, parent, second) | false => next)
  out := {row: merged, leaf: (both? | true => leaf | false => bits/wrapping-add(leaf, 1u64)),
    branch: (both? | true => bits/wrapping-add(branch, 2u64) | false => next-branch)}.

level6-medium-tree-step(row<[u32]:1,672>, leaf<u64>, branch<u64>, built<u64>, last<u64>) => (out<level6-medium-tree-merge>) :=
  first-leaf := bits/and(level6-medium-tree-data(row, leaf), 4294966272u64)
  second-leaf := bits/and(level6-medium-tree-data(row, bits/wrapping-add(leaf, 1u64)), 4294966272u64)
  first := level6-medium-tree-data(row, branch)
  frequency := bits/and(first, 4294966272u64)
  symbol := bits/and(level6-medium-tree-data(row, built), 1023u64)
  leaves := bits/wrapping-add(leaf, 1u64) <= last && (branch == built || second-leaf <= frequency)
  second := (leaves? | true => 0u64 | false => level6-medium-tree-data(row, bits/wrapping-add(branch, 1u64)))
  branches := bits/wrapping-add(branch, 2u64) <= built && (leaf > last || bits/and(second, 4294966272u64) < first-leaf)
  out := (leaves?
    | true => level6-medium-tree-leaves(row, leaf, branch, built, first-leaf, second-leaf, symbol)
    | false => level6-medium-tree-with-branch(row, leaf, branch, built, first-leaf, frequency, first, second, symbol, branches)).

level6-medium-tree(row<[u32]:1,672>, leaf<u64>, branch<u64>, built<u64>, last<u64>) => (out<[u32]:1,672>) :=
  row-span! := sequence/length(row) >= 672u64
  more := built < last
  next := (more?
    | true => level6-medium-tree-step(row, leaf, branch, built, last)
    | false => {row: row, leaf: leaf, branch: branch})
  out := (more?
    | true => level6-medium-tree(next.row, next.leaf, next.branch, bits/wrapping-add(built, 1u64), last)
    | false => next.row).

"""


def definition(text, name):
    return re.search(rf"^{name}\([^\n]+\n.+?(?=\n\n)", text, re.M | re.S)[0]


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("mode", choices=("small-sort", "direct-counts", "tree"))
    args = cli.parse_args()
    source = args.origin.read_text()
    if args.mode == "small-sort":
        original = definition(source, "level6-medium-sort-and-assign")
        new = original.split("  sorted :=", 1)[0] + """  sorted := (base != 0u64?
    | true => huff-sort-key-gaps(active, used, 66573u64)
    | false => level6-medium-bucket-words(active, used))
  out := level6-medium-normal-code(sorted, used, maximum, active, entries, base, data)."""
        bucket = """level6-medium-bucket-words(active<[u32]>, used<u64>) => (out<[u32]>) :=
  sorted := level6-small-sort(active, used)
  ready := sequence/with-capacity(0u32, used)
  out := sequence/append-sublist(ready, sorted.state, 0u64, used)."""
        source = source.replace(original, bucket + "\n\n" + new)
    elif args.mode == "direct-counts":
        start = source.index("level6-medium-load-tallies(")
        stop = source.index("level6-medium-make-tallied-code(", start)
        source = source[:start] + SINGLE_COUNTS + source[stop:]
    else:
        original = definition(source, "level6-medium-normal-code")
        new = original.replace("sorted<[u32]>", "sorted<[u32]:1,672>")
        new = new.replace("huff-build-tree(sorted, used)", "level6-medium-tree(sorted, 0u64, 0u64, 0u64, used - 1u64)")
        source = source.replace(original, TREE + new)
    args.destination.write_text(source)


if __name__ == "__main__":
    main()
