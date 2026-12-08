"""Compute the selected match's distance slot directly."""

from argparse import ArgumentParser
from pathlib import Path


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("origin", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-medium-record-match(history<")
    end = source.index("\n\n", start)
    record = source[start:end]
    original = "optimal-offset-slot(distance, deflate-table-offset-slots)"
    assert record.count(original) == 1
    record = record.replace(original, "level6-offset-slot(distance)")
    args.destination.write_text(source[:start] + record + source[end:])


if __name__ == "__main__":
    main()
