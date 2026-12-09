"""Retain the public scan, cache allocation and block carry in a diagnostic driver."""

import argparse
from pathlib import Path


def reduce_encoder(text):
    before, function, rest = text.partition("\noptimal-compress-blocks(")
    if not function:
        raise ValueError("missing frozen block caller")
    caller, separator, after = rest.partition("\ndeflate-fixed-litlen-lens :=")
    if not separator:
        raise ValueError("missing block caller boundary")
    prefix, planning, work = caller.partition("  block-length := collected.block-end")
    dropped, resume, remaining = work.partition("  carried := optimal-carry-block(")
    if not planning or not resume or "block-flush-packed(" not in dropped:
        raise ValueError("expected frozen planning and writing calls")
    caller = prefix + resume + remaining
    for old, new in (
        ("next-nodes := selected.nodes", "next-nodes := nodes"),
        ("next-only-literals := selected.used-only-literals", "next-only-literals := previous-only-literals"),
        ("next-bytes := flushed.bytes", "next-bytes := sequence/append(bytes, huff-byte(byte(input, next-position - 1u64)))"),
        ("next-bitbuf := flushed.bitbuf", "next-bitbuf := bitbuf"),
        ("next-bitcount := flushed.bitcount", "next-bitcount := bitcount"),
        ("selected.costs, planned.saved", "costs, saved"),
    ):
        if caller.count(old) != 1:
            raise ValueError(f"expected one caller binding for {old}")
        caller = caller.replace(old, new)
    return before + function + caller + separator + after


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("encoder", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    args.output.write_text(reduce_encoder(args.encoder.read_text()))


if __name__ == "__main__":
    main()
