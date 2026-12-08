"""Carry one scalar result out of a guarded suffix candidate visit."""

from argparse import ArgumentParser
from pathlib import Path


WALK = """// Zero represents a match. A positive distance plus a U16 link
// stays positive on a miss, including when the link is zero.
level6-window-suffix-outcome(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, suffix-at<u64>, tail-key<u32>, distance<u64>) => (out<u64>) :=
  prior := bits/wrapping-sub(position, distance)
  next := bits/wrapping-add(distance, level6-window-current(links, prior))
  candidate := bits/wrapping-sub(suffix-at, distance)
  ending := load-prefix(input, candidate)
  out := (level6-window-compares-prefix(input, prior, key, tail-key, ending)?
    | true => @MATCH@
    | false => next).

level6-window-suffix-loop(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, suffix-at<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => (out<u64>) :=
  outcome := (distance >= 32768u64?
    | true => 32768u64
    | false => (distance > suffix-at?
      | true => 32768u64
      | false => level6-window-suffix-outcome(links, input, position, key, suffix-at, tail-key, distance)))
  out := (@FOUND@?
    | true => level6-reference-found(distance, attempts)
    | false => ((outcome < 32768u64 && attempts > 1u64)?
      | true => level6-window-suffix-loop(links, input, position, key, suffix-at, tail-key, outcome, bits/wrapping-sub(attempts, 1u64))
      | false => 0u64)).

"""


BOUNDED = """level6-window-suffix-loop(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, suffix-at<u64>, tail-key<u32>, limit<u64>, distance<u64>, attempts<u64>) => (out<u64>) :=
  outcome := level6-window-suffix-outcome(links, input, position, key, suffix-at, tail-key, distance)
  out := (outcome == 0u64?
    | true => level6-reference-found(distance, attempts)
    | false => ((outcome <= limit && attempts > 1u64)?
      | true => level6-window-suffix-loop(links, input, position, key, suffix-at, tail-key, limit, outcome, bits/wrapping-sub(attempts, 1u64))
      | false => 0u64)).

level6-window-suffix-admit(links<[u16]:1,98304>, input<[u8]>, position<u64>, key<u32>, suffix-at<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => (out<u64>) :=
  limit := bt-minimum(32767u64, suffix-at)
  out := (distance <= limit?
    | true => level6-window-suffix-loop(links, input, position, key, suffix-at, tail-key, limit, distance, attempts)
    | false => 0u64).

"""


def transform(source, outcome):
    if outcome in ("zero", "bounded"):
        loop = WALK.replace("@MATCH@", "0u64").replace("@FOUND@", "outcome == 0u64")
    else:
        loop = WALK.replace("@MATCH@", "9223372036854775808u64").replace(
            "@FOUND@", "bits/and(outcome, 9223372036854775808u64) != 0u64")
        loop = loop.replace("// Zero represents a match. A positive distance plus a U16 link\n"
                            "// stays positive on a miss, including when the link is zero.\n",
                            "// The high bit represents a match. A live distance and one U16 link\n"
                            "// sum to at most 98,302.\n")
    called = "level6-window-suffix-loop"
    if outcome == "bounded":
        loop = loop[:loop.index("level6-window-suffix-loop(")] + BOUNDED
        called = "level6-window-suffix-admit"
    begin = source.index("#WindowSuffix(links<")
    end = source.index("level6-window-prefix(", begin)
    source = source[:begin] + loop + source[end:]
    original = "#WindowSuffix(links, input, position, key, suffix-at, tail-key, first, attempts)"
    assert source.count(original) == 1
    return source.replace(original, f"{called}(links, input, position, key, suffix-at, tail-key, first, attempts)")


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("outcome", choices=("zero", "high-bit", "bounded"))
    args = cli.parse_args()
    with args.output.open("x") as output:
        output.write(transform(args.input.read_text(), args.outcome))


if __name__ == "__main__":
    main()
