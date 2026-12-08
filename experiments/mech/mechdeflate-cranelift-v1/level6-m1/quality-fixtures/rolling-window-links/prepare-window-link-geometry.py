"""Give the fixed-row parser its row rank and exact initialized length."""

from argparse import ArgumentParser
from pathlib import Path


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--assert-length", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    begin = source.index("// A distance occupies one halfword.")
    end = source.index("level6-reference-compress-mixed(input<", begin)
    section = source[begin:end].replace("<[u16]>", "<[u16]:1,_>")
    if args.assert_length:
        marker = "  links := level6-indexed-build(level6-indexed-seeded-heads(), empty, input, 1u64, stop)\n"
        assert section.count(marker) == 1
        section = section.replace(marker, marker + "  indexed-span! := sequence/length(links) == stop\n")
    args.destination.write_text(source[:begin] + section + source[end:])


if __name__ == "__main__":
    main()
