"""Load the next predecessor alongside the candidate's input word."""

from argparse import ArgumentParser
from pathlib import Path


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def transform(section):
    link = "bt-word16(history[bits/wrapping-add(321u64, bits/and(node, 65535u64))])"
    start = section.index("level6-medium-eligible-prefix(")
    end = section.index("level6-medium-ending-equals(", start)
    prefix = section[start:end]
    prefix = once(prefix, f"| true => ({link}?", "| true => (following?")
    prefix = once(prefix, "  prior := bits/wrapping-sub(node, 1u64)",
                  f"  following := {link}\n  prior := bits/wrapping-sub(node, 1u64)")
    prefix = once(prefix, "| true => level6-medium-prefix-record(difference, node, attempts)",
                  "| true => bits/or(level6-medium-prefix-record(difference, node, attempts), bits/shift-left-wrap(following, 32u64))")
    section = section[:start] + prefix + section[end:]
    start = section.index("level6-medium-eligible-ending(")
    end = section.index("level6-medium-wide-candidate(", start)
    ending = section[start:end]
    ending = once(ending, f"| true => ({link}?", "| true => (following?")
    ending = once(ending, "  prior := bits/wrapping-sub(node, 1u64)",
                  f"  following := {link}\n  prior := bits/wrapping-sub(node, 1u64)")
    ending = once(ending, "| true => bits/or(bits/shift-left-wrap(8u64, 24u64), level6-reference-found(node, attempts))",
                  """| true => bits/or(bits/or(bits/shift-left-wrap(8u64, 24u64), level6-reference-found(node, attempts)),
        bits/shift-left-wrap(following, 32u64))""")
    section = section[:start] + ending + section[end:]
    section = once(section, "bt-word16(history[bits/wrapping-add(321u64, bits/and(ordinal, 65535u64))])?",
                   "bits/shift-right-wrap(found, 32u64)?")
    section = once(section, "  ordinal := bits/and(found, 65535u64)\n  out := (remaining",
                   "  out := (remaining")
    return once(section, "  interim := bits/shift-right-wrap(found, 24u64)",
                "  interim := bits/and(bits/shift-right-wrap(found, 24u64), 255u64)")


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("origin", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-medium-prefix-record(")
    end = source.index("level6-medium-probe-position(", start)
    section = transform(source[start:end])
    args.destination.write_text(source[:start] + section + source[end:])


if __name__ == "__main__":
    main()
