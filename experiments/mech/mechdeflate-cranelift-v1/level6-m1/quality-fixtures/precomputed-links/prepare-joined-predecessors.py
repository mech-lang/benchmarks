"""Intersect the initial-word and ending-word predecessor chains."""

from argparse import ArgumentParser
from pathlib import Path


MATCH = """// Both chains descend in source order. Move the newer cursor first.
// Only the initial-word chain spends the reference attempt budget.
level6-medium-intersect(history<[u16]:1,75856>, input<[u8]>, query<u64>, mask<u64>, tail<u64>, ending<u32>, longer<bool>, node<u64>, shifted<u64>, attempts<u64>, extra<u64>) => (out<u64>) :=
  projected := bits/wrapping-sub(shifted, tail)
  equal := node == projected
  prior := bits/wrapping-sub(node, 1u64)
  delta := (equal? | true => bits/xor(query, word-readable(input, prior)) | false => 18446744073709551615u64)
  agrees := bits/and(delta, mask) == 0u64
  matched := (longer?
    | true => (delta == 0u64? | true => prefix-readable(input, bits/wrapping-add(prior, tail)) == ending | false => false)
    | false => agrees)
  ending-first := projected > node
  can-walk := !matched && (ending-first || attempts > 1u64)
  cursor := (ending-first? | true => shifted | false => node)
  advance := (can-walk? | true => bt-word16(history[bits/wrapping-add(65536u64, cursor)]) | false => 0u64)
  next := (ending-first? | true => node | false => advance)
  shifted-next := (ending-first? | true => advance | false => shifted)
  attempts-next := (ending-first? | true => attempts | false => bits/wrapping-sub(attempts, 1u64))
  extra-next := (ending-first? | true => bits/wrapping-sub(extra, 1u64) | false => extra)
  out := (matched?
    | true => (longer? | true => level6-reference-found(node, attempts) | false => level6-medium-prefix-record(delta, node, attempts))
    | false => ((next != 0u64 && shifted-next > tail)?
      | true => @RECURSE@
      | false => 0u64)).

"""


RECURSE = "level6-medium-intersect(history, input, query, mask, tail, ending, longer, next, shifted-next, attempts-next, extra-next)"
BOUNDED = """(extra-next != 0u64?
        | true => @RECURSE@
        | false => (longer?
          | true => level6-medium-eligible-ending(history, input, query, tail, ending, 0u64, next, attempts-next)
          | false => level6-medium-eligible-prefix(history, input, query, mask, 0u64, next, attempts-next)))"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--bound", type=int, default=0, choices=(0, 4, 8, 16))
    args = cli.parse_args()
    source = args.origin.read_text()
    begin = source.index("level6-medium-wide-candidate(history<")
    end = source.index("level6-medium-wide-walk(history<", begin)
    candidate = source[begin:end]
    first = candidate.index("  ordinal :=")
    candidate = candidate[:first] + f"""  shifted := (tail != 0u64? | true => bt-word16(history[bits/wrapping-add(65537u64, offset)]) | false => 0u64)
  ending := (longer && shifted > tail? | true => prefix-readable(input, offset) | false => 0u32)
  out := (tail != 0u64?
    | true => (shifted > tail?
      | true => level6-medium-intersect(history, input, query, required, tail, ending, longer, node, shifted, attempts, {args.bound}u64)
      | false => 0u64)
    | false => level6-medium-eligible-prefix(history, input, query, required, 0u64, node, attempts)).

"""
    recur = BOUNDED.replace("@RECURSE@", RECURSE) if args.bound else RECURSE
    match = MATCH.replace("@RECURSE@", recur)
    args.destination.write_text(source[:begin] + match + candidate + source[end:])


if __name__ == "__main__":
    main()
