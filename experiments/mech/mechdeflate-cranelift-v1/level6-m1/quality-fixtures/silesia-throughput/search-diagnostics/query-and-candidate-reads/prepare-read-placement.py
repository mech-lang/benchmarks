"""Use the admitted query window and compare a candidate before forwarding its state."""

from argparse import ArgumentParser
from pathlib import Path


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def transform(source, mode):
    start = source.index("level6-window-find-key(")
    end = source.index("level6-window-find(", start)
    query = source[start:end]
    query = once(query, "  key := load-prefix(input, position)", "  key := prefix-readable(input, position)")
    source = source[:start] + query + source[end:]
    if mode in ("comparison", "guarded"):
        start = source.index("#WindowSuffix(")
        end = source.index("level6-window-prefix(", start)
        loop = source[start:end]
        loop = once(loop, "  | :Choose(distance<u64>, attempts<u64>, prior<u64>, next<u64>, ending<u32>)",
                    "  | :Choose(distance<u64>, attempts<u64>, next<u64>, matched<bool>)")
        loop = once(loop, """        ending := load-prefix(input, candidate)
      } -> :Choose(distance, attempts, prior, next, ending)
  :Choose(distance, attempts, prior, next, ending)
    | level6-window-compares-prefix(input, prior, key, tail-key, ending) ->""",
                    """        ending := load-prefix(input, candidate)
        matched := level6-window-compares-prefix(input, prior, key, tail-key, ending)
      } -> :Choose(distance, attempts, next, matched)
  :Choose(distance, attempts, next, matched)
    | matched ->""")
        if mode == "guarded":
            loop = once(loop, "| distance > suffix-at ->", "| distance > position ->")
            loop = once(loop, "prior := bits/wrapping-sub(position, distance)", "prior := position - distance")
        source = source[:start] + loop + source[end:]
    if mode == "guarded":
        start = source.index("level6-window-ending(")
        end = source.index("level6-window-search(", start)
        query = once(source[start:end], "at := bits/wrapping-add(position, tail)", "at := position + tail")
        source = source[:start] + query + source[end:]
    return source


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("mode", choices=("query", "comparison", "guarded"))
    args = cli.parse_args()
    with args.output.open("x") as output:
        output.write(transform(args.source.read_text(), args.mode))


if __name__ == "__main__":
    main()
