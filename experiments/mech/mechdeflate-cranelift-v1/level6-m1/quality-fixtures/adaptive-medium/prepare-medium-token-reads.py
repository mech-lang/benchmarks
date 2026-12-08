"""Read only the admitted match and recipe entries in the medium writer."""

from argparse import ArgumentParser
from pathlib import Path


def replace_once(source, old, new):
    assert source.count(old) == 1
    return source.replace(old, new)


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("origin", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-medium-record-match(history<")
    end = source.index("level6-medium-write-compressed(", start)
    section = source[start:end]
    section = replace_once(section, "bt-word32(huff-get32(deflate-packed-writer-recipes, length))",
                           "bt-word32(deflate-packed-writer-recipes[bits/wrapping-add(length, 1u64)])")
    section = replace_once(section, "huff-get64(tokens, at)", "tokens[bits/wrapping-add(at, 1u64)]")
    args.destination.write_text(source[:start] + section + source[end:])


if __name__ == "__main__":
    main()
