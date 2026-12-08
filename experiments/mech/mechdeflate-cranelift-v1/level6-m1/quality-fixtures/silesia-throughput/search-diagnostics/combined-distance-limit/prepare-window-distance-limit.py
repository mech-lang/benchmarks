"""Combine the suffix walk's distance limits before entering the loop."""

from argparse import ArgumentParser
from pathlib import Path


def transform(source):
    begin = source.index("#WindowSuffix(links<")
    end = source.index("level6-window-prefix(links<", begin)
    suffix = source[begin:end]
    signature = "suffix-at<u64>, tail-key<u32>, distance<u64>, attempts<u64>"
    assert suffix.count(signature) == 1
    suffix = suffix.replace(signature, "suffix-at<u64>, tail-key<u32>, limit<u64>, distance<u64>, attempts<u64>")
    call = "#WindowSuffix(links, input, position, key, suffix-at, tail-key, distance, attempts)"
    assert suffix.count(call) == 1
    suffix = suffix.replace(call, call.replace("tail-key, distance", "tail-key, limit, distance"))
    guards = """    | distance >= 32768u64 -> :Done(0u64)
    | distance > suffix-at -> :Done(0u64)"""
    assert suffix.count(guards) == 1
    suffix = suffix.replace(guards, "    | distance > limit -> :Done(0u64)")
    source = source[:begin] + suffix + source[end:]
    entry = "  out := #WindowSuffix(links, input, position, key, suffix-at, tail-key, first, attempts)."
    assert source.count(entry) == 1
    return source.replace(entry, """  limit := bt-minimum(suffix-at, 32767u64)
  out := #WindowSuffix(links, input, position, key, suffix-at, tail-key, limit, first, attempts).""")


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    with args.output.open("x") as output:
        output.write(transform(args.source.read_text()))


if __name__ == "__main__":
    main()
