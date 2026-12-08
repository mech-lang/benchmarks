"""Rebase a packed predecessor bucket only when its epoch changes."""

from argparse import ArgumentParser
from pathlib import Path
import runpy


HEADS = """// The top halfword records the epoch of the three predecessor positions.
level6-window-epoch(position<u64>) => (out<u64>) :=
  out := bits/and(bits/shift-right-wrap(position, 15u64), 65535u64).

level6-window-head-positions(head<u64>, epoch<u64>) => (out<u64>) :=
  stamp := bits/shift-right-wrap(head, 48u64)
  age := bits/and(bits/wrapping-sub(epoch, stamp), 65535u64)
  positions := bits/and(head, 281474976710655u64)
  out := (age == 0u64?
    | true => positions
    | false => (age == 1u64? | true => level6-window-rebase-packet(positions) | false => 0u64)).

level6-window-keep-head(head<u64>, previous<u64>) => (out<u64>) :=
  out := (bits/shift-right-wrap(head, 48u64) == previous? | true => head | false => 0u64).

// Each half-period keeps only the preceding epoch. This prevents a stale
// stamp from becoming live again after the sixteen-bit epoch wraps.
level6-window-refresh-heads(heads<[u64]:1,98304>, previous<u64>) => (out<[u64]:1,98304>) :=
  out := [level6-window-keep-head(heads[i], previous) | i <- 1u64..=98304u64].

"""


def transform(source):
    methods = runpy.run_path(str(Path(__file__).with_name("prepare-absolute-packets.py")))
    source = methods["transform"](source, 3, "packet")
    once = methods["replace_one"]
    start = source.index("// A bucket holds the latest positions.")
    source = source[:start] + HEADS + source[start:]
    start = source.index("level6-window-index-key(")
    stop = source.index("level6-window-link-packet(", start)
    region = source[start:stop]
    region = once(region, "position<u64>, key<u64>)", "position<u64>, epoch<u64>, key<u64>)")
    region = once(region, "position<u64>, word<u64>)", "position<u64>, epoch<u64>, word<u64>)")
    region = once(region, "  previous4 := heads[head4]\n  previous3 := heads[head3]",
                  "  previous4 := level6-window-head-positions(heads[head4], epoch)\n"
                  "  previous3 := level6-window-head-positions(heads[head3], epoch)\n"
                  "  stamp := bits/shift-left-wrap(epoch, 48u64)")
    region = once(region, """  indexed[head4] = bits/or(bits/shift-left-wrap(previous4, 16u64), ordinal)
  indexed[head3] = ordinal""", """  shifted := bits/and(bits/shift-left-wrap(previous4, 16u64), 281474976710655u64)
  indexed[head4] = bits/or(stamp, bits/or(shifted, ordinal))
  indexed[head3] = bits/or(stamp, ordinal)""")
    region = once(region, "level6-window-index-key(heads, links, position, word)", "level6-window-index-key(heads, links, position, epoch, word)")
    for step, shift in ((1, 8), (2, 16), (3, 24)):
        old = f"bits/wrapping-add(position, {step}u64), bits/shift-right-wrap(word, {shift}u64))"
        new = f"bits/wrapping-add(position, {step}u64), epoch, bits/shift-right-wrap(word, {shift}u64))"
        region = once(region, old, new)
    region = once(region, "  four := left >= 4u64\n", "  four := left >= 4u64\n  epoch := level6-window-epoch(position)\n")
    region = once(region, "level6-window-index-group(heads, links, position, word-readable", "level6-window-index-group(heads, links, position, epoch, word-readable")
    region = once(region, "level6-window-index-key(heads, links, position, bt-word32", "level6-window-index-key(heads, links, position, epoch, bt-word32")
    region = once(
        region,
        "  heads := (bits/and(start, 32767u64) == 0u64? | true => level6-window-rebase-packet(head-row) | false => head-row)",
        """  refresh := start != 0u64 && bits/and(start, 1073741823u64) == 0u64
  previous := bits/and(bits/wrapping-sub(level6-window-epoch(start), 1u64), 65535u64)
  heads := (refresh? | true => level6-window-refresh-heads(head-row, previous) | false => head-row)""",
    )
    return source[:start] + region + source[stop:]


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    with args.output.open("x") as output:
        output.write(transform(args.source.read_text()))


if __name__ == "__main__":
    main()
