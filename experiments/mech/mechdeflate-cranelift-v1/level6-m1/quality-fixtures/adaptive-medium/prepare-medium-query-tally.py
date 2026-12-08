"""Reuse the query's low byte when a primary probe produces a literal."""

from argparse import ArgumentParser
from pathlib import Path


WORD = """level6-medium-query(input<[u8]>, position<u64>, maximum<u64>) => (out<u64>) :=
  out := (maximum >= 8u64?
    | true => word-readable(input, position)
    | false => bt-word32(prefix-readable(input, position))).

"""


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("origin", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--word-on-empty", action="store_true")
    args = parser.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-medium-probe-position(")
    end = source.index("// The lookahead search receives a floor", start)
    probe = source[start:end]
    probe = once(probe, "floor, attempts, node)", "floor, attempts, node, level6-medium-query(input, position, maximum))")
    probe = once(probe, "attempts<u64>, node<u64>) => (out<u64>)", "attempts<u64>, node<u64>, query<u64>) => (out<u64>)")
    probe = once(probe, "position, word-readable(input, position), maximum", "position, query, maximum")
    probe = once(probe, "position, bt-word32(prefix-readable(input, position)), maximum", "position, query, maximum")
    source = source[:start] + WORD + probe + source[end:]
    start = source.index("level6-medium-seek(history<")
    end = source.index("level6-medium-lazy(history<", start)
    scan = source[start:end]
    load = "level6-medium-query(input, position, maximum)"
    if not args.word_on_empty:
        load = f"(node != 0u64? | true => {load} | false => byte-readable(input, position))"
    scan = once(scan, "  probe := (node != 0u64?",
                f"""  maximum := bt-minimum(bits/wrapping-sub(end, position), 258u64)
  query := (more? | true => {load} | false => 0u64)
  probe := (node != 0u64?""")
    scan = once(scan, "position, bt-minimum(bits/wrapping-sub(end, position), 258u64), floor, 35u64, node)",
                "position, maximum, floor, 35u64, node, query)")
    scan = once(scan, "level6-medium-increment(history, byte-readable(input, position))",
                "level6-medium-increment(history, bits/and(query, 255u64))")
    args.destination.write_text(source[:start] + scan + source[end:])


if __name__ == "__main__":
    main()
