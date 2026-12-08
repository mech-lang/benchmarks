"""Keep predecessor positions in the epoch of the position that stored them."""

from argparse import ArgumentParser
from pathlib import Path


INDEX = """// A bucket holds the latest positions. The link row keeps its prior contents.
level6-window-index-key(heads<[@TYPE@]:1,98304>, links<[@TYPE@]:1,98304>, position<u64>, key<u64>) => (out<level6-window-rows>) :=
  head4 := level6-window-head4(key)
  head3 := level6-window-head3(key)
  ordinal := level6-window-ordinal(position)
  previous4 := heads[head4]
  previous3 := @WIDE3@
  ~indexed := heads
  indexed[head4] = @HEAD@
  indexed[head3] = @ORDINAL@
  ~distances := links
  distances[level6-window-slot4(position)] = previous4
  distances[level6-window-slot3(position)] = @SHORT@
  out := {heads: indexed, links: distances}.

level6-window-rebase-packet(word<@TYPE@>) => (out<@TYPE@>) :=
  raw := @RAW@
  marks := bits/and(raw, 9223512776490647552u64)
  keep := bits/wrapping-sub(marks, bits/shift-right-wrap(marks, 15u64))
  out := @REBASED@.

level6-window-ordinal(position<u64>) => (out<u64>) :=
  out := bits/wrapping-add(32768u64, bits/and(position, 32767u64)).

"""

LINK = """level6-window-link-packet(links<[@TYPE@]:1,98304>, position<u64>) => (out<u64>) :=
  out := @LINK@.

level6-window-current(links<[@TYPE@]:1,98304>, position<u64>) => (out<u64>) :=
  last := bits/and(level6-window-link-packet(links, position), 65535u64)
  out := bits/wrapping-sub(level6-window-ordinal(position), last).

"""

SUFFIX = """// A live predecessor occupies this epoch or the preceding epoch.
// The low bit of their epoch numbers selects the packet's position bias.
level6-window-packet-bias(position<u64>, prior<u64>) => (out<u64>) :=
  epoch := bits/and(bits/xor(position, prior), 32768u64)
  out := bits/wrapping-add(level6-window-ordinal(position), epoch).

#WindowPacket(links<[@TYPE@]:1,98304>, input<[u8]>, position<u64>, key<u32>, suffix-at<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => <u64>
  | :Read(distance<u64>, attempts<u64>, rest<u64>, bias<u64>, lanes<u64>)
  | :Choose(distance<u64>, attempts<u64>, rest<u64>, bias<u64>, lanes<u64>, prior<u64>, ending<u32>)
  | :Done(word<u64>).
#WindowPacket(links, input, position, key, suffix-at, tail-key, distance, attempts) -> :Read(distance, attempts, 0u64, 0u64, 0u64)
  :Read(distance, attempts, rest, bias, lanes)
    | distance == 0u64 || distance >= 32768u64 || distance > position -> :Done(0u64)
    | * -> {
        prior := bits/wrapping-sub(position, distance)
        candidate := bits/wrapping-sub(suffix-at, distance)
        ending := load-prefix(input, candidate)
      } -> :Choose(distance, attempts, rest, bias, lanes, prior, ending)
  :Choose(distance, attempts, rest, bias, lanes, prior, ending)
    | level6-window-compares-prefix(input, prior, key, tail-key, ending) -> :Done(level6-reference-found(distance, attempts))
    | attempts <= 1u64 -> :Done(0u64)
    | lanes == 0u64 -> {
        packet := level6-window-link-packet(links, prior)
        origin := level6-window-packet-bias(position, prior)
        next := bits/wrapping-sub(origin, bits/and(packet, 65535u64))
      } -> :Read(next, bits/wrapping-sub(attempts, 1u64), bits/shift-right-wrap(packet, 16u64), origin, @EXTRA@u64)
    | * -> {
        next := bits/wrapping-sub(bias, bits/and(rest, 65535u64))
      } -> :Read(next, bits/wrapping-sub(attempts, 1u64), bits/shift-right-wrap(rest, 16u64), bias, bits/wrapping-sub(lanes, 1u64))
  :Done(word) => word.

"""


def replace_one(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def transform(source, lanes, chain):
    def wide(expression):
        return f"bt-word32({expression})" if lanes == 2 else expression

    def narrow(expression):
        return f"bt-narrow32({expression})" if lanes == 2 else expression

    words = {
        "TYPE": "u32" if lanes == 2 else "u64",
        "EXTRA": str(lanes - 1),
        "WIDE3": wide("heads[head3]"),
        "HEAD": narrow(f"bits/or(bits/shift-left-wrap({wide('previous4')}, 16u64), ordinal)"),
        "ORDINAL": narrow("ordinal"),
        "SHORT": narrow("bits/wrapping-sub(ordinal, previous3)"),
        "RAW": wide("word"),
        "REBASED": narrow("bits/and(raw, keep)"),
        "LINK": wide("links[level6-window-slot4(position)]"),
    }

    def render(template):
        for term, content in words.items():
            template = template.replace(f"@{term}@", content)
        assert "@" not in template
        return template

    source = source.replace("<[u16]:1,98304>", f"<[{words['TYPE']}]:1,98304>")
    source = replace_one(source, "out := [0u16 | i <- 0u64..=98303u64]", f"out := [0{words['TYPE']} | i <- 0u64..=98303u64]")
    source = replace_one(source, "(seed? | true => 32768u16 | false => 0u16)", f"(seed? | true => 32768{words['TYPE']} | false => 0{words['TYPE']})")
    begin = source.index("level6-window-index-key(")
    end = source.index("level6-window-index-group(", begin)
    source = source[:begin] + render(INDEX) + source[end:]
    source = replace_one(source, "=> rebase-node(head-row)", "=> level6-window-rebase-packet(head-row)")
    begin = source.index("level6-window-current(")
    end = source.index("level6-window-next(", begin)
    source = source[:begin] + render(LINK) + source[end:]
    source = replace_one(
        source, "bt-word16(link-row[level6-window-slot3(position)])",
        wide("link-row[level6-window-slot3(position)]"),
    )
    if chain == "packet":
        begin = source.index("#WindowSuffix(")
        end = source.index("level6-window-prefix(", begin)
        source = source[:begin] + render(SUFFIX) + source[end:]
        source = replace_one(
            source, "#WindowSuffix(links, input, position, key, suffix-at, tail-key, first, attempts).",
            "#WindowPacket(links, input, position, key, suffix-at, tail-key, first, attempts).",
        )
    return source


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("lanes", choices=(2, 4), type=int)
    cli.add_argument("chain", choices=("scalar", "packet"))
    args = cli.parse_args()
    with args.output.open("x") as output:
        output.write(transform(args.source.read_text(), args.lanes, args.chain))


if __name__ == "__main__":
    main()
