"""Use already matched bytes when the indexed comparison windows overlap."""

from argparse import ArgumentParser
from pathlib import Path


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--check-one-leading-byte", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-indexed-suffix-equals(input<")
    end = source.index("level6-indexed-probe(links<", start)
    section = source[start:end]
    if args.check_one_leading_byte:
        section = once(section, "    | true => prefix-readable(input, prior) == key\n    | false => false).",
                       """    | true => (tail == 1u64?
      | true => byte-readable(input, prior) == bits/and(bt-word32(key), 255u64)
      | false => prefix-readable(input, prior) == key)
    | false => false).""")
    section = once(section,
                   "  width := (remaining != 0u64? | true => extend-length(input, position, prior, 4u64, maximum) | false => best)",
                   """  proved := (best <= 7u64? | true => bits/wrapping-add(tail, 4u64) | false => 4u64)
  width := (remaining != 0u64? | true => extend-length(input, position, prior, proved, maximum) | false => best)""")
    args.destination.write_text(source[:start] + section + source[end:])


if __name__ == "__main__":
    main()
