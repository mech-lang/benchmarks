"""Check the required prefix without constructing a full-width mask."""

from argparse import ArgumentParser
from pathlib import Path


def replace(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("origin", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("mode", choices=("shift", "width"))
    args = parser.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-medium-prefix-record(")
    end = source.index("level6-medium-resolved-probe(", start)
    section = source[start:end]
    if args.mode == "shift":
        # A left shift discards exactly the high bits that the old mask
        # cleared. Keep the unshifted word to report the full match width.
        section = section.replace("required", "shift")
        section = replace(section, "bits/and(difference, shift) == 0u64",
                          "bits/shift-left-wrap(difference, shift) == 0u64")
        section = replace(section, "  shift := bits/shift-right-wrap(18446744073709551615u64, mask-shift)\n", "")
        section = replace(section, "history, input, query, shift, node,", "history, input, query, mask-shift, node,")
    else:
        # An exact width of eight includes an all-zero difference.
        section = section.replace("required", "floor")
        section = replace(section, "level6-medium-prefix-record(difference<u64>, node<u64>, attempts<u64>) => (out<u64>) :=\n  width := bits/shift-right-wrap(bits/trailing-zeros(difference), 3u64)",
                          "level6-medium-prefix-record(width<u64>, node<u64>, attempts<u64>) => (out<u64>) :=")
        section = replace(section, "  out := (bits/and(difference, floor) == 0u64?\n    | true => level6-medium-prefix-record(difference, node, attempts)",
                          """  width := bits/shift-right-wrap(bits/trailing-zeros(difference), 3u64)
  out := (width > floor?
    | true => level6-medium-prefix-record(width, node, attempts)""")
        section = replace(section, """  mask-shift := bits/wrapping-sub(56u64, bits/shift-left-wrap(best, 3u64))
  floor := bits/shift-right-wrap(18446744073709551615u64, mask-shift)
""", "")
        section = replace(section, "history, input, query, floor, node,", "history, input, query, best, node,")
    args.destination.write_text(source[:start] + section + source[end:])


if __name__ == "__main__":
    main()
