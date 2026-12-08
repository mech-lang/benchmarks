"""Borrow the distance ring throughout a bounded chain of lazy decisions."""

from argparse import ArgumentParser
from pathlib import Path
import re


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def borrow_lazy(rolling, static):
    begin = rolling.index("<level6-indexed-step> :=")
    end = rolling.index("level6-reference-compress-mixed(input<", begin)
    section = rolling[begin:end]
    declaration, _, rest = section.partition("\n")
    width = re.search(r"links<\[u16\]:1,(\d+)>", declaration)[1]
    phase = once(declaration, f"heads<[u32]:1,65536> links<[u16]:1,{width}> filled<u64> safe<u64> ", "")
    section = phase + "\n" + rest
    a = static.index("level6-indexed-lazy(input<")
    b = static.index("level6-indexed-seek(input<", a)
    lazy = static[a:b].replace("links<[u16]>", f"links<[u16]:1,{width}>")
    a = section.index("level6-indexed-lazy(input<")
    b = section.index("level6-indexed-seek(input<", a)
    section = section[:a] + lazy + section[b:]
    section = once(section, "level6-indexed-lazy(input, found.heads, found.links, found.filled, found.safe, tokens,",
                   "level6-indexed-lazy(input, found.links, tokens,")
    for member in ("heads", "links", "filled", "safe"):
        section = section.replace(f"step.{member}", f"found.{member}")
    section = once(section, "{heads: found.heads, links: found.links, filled: found.filled, safe: found.safe, tokens: tokens, frequencies: counted, observations: seen, position: found.position}",
                   "{tokens: tokens, frequencies: counted, observations: seen, position: found.position}")
    rolling = rolling[:begin] + section + rolling[end:]
    rolling = once(rolling, "bits/wrapping-sub(stop, 64u64)", "bits/wrapping-sub(stop, 160u64)")
    rolling = once(rolling, """// A preferred match is at most 65 bytes, so an improving ending word
// starts within the next 61 positions. Delay probes near the end of an
// indexed batch until the next batch is ready. Keep those deferrals
// inside the literal scan so they never change block split decisions.""", """// A lazy deferral increases four times the length plus the distance's
// leading zero count by at least three. While another probe is possible,
// that score is between 65 and 319. At most 85 lookahead positions are
// probed, and an ending word starts at most 61 positions beyond a probe.
// Retaining 160 indexed positions lets the lazy walk borrow the ring.
// Refills stay inside the literal scan and preserve block split checks.""")
    return rolling


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("rolling", type=Path)
    cli.add_argument("static", type=Path)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    args.destination.write_text(borrow_lazy(args.rolling.read_text(), args.static.read_text()))


if __name__ == "__main__":
    main()
