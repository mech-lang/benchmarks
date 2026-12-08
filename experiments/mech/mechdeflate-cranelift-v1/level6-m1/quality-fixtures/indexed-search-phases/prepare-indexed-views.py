"""Carry the same read-only indexed views through each consuming phase."""

from argparse import ArgumentParser
from pathlib import Path


def once(text, before, after):
    assert text.count(before) == 1, before
    return text.replace(before, after)


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--include-input", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-indexed-search(links<")
    stop = source.index("level6-indexed-compress(input<", start)
    body = source[start:stop]
    layouts = "links<[u16]:1,_> "
    if args.include_input:
        layouts += "input<[u8]> "
    prefix = "<level6-indexed-match> := <{" + layouts + "length<u64> distance<u64>}>\n\n"
    direct = "links: links, " + ("input: input, " if args.include_input else "")
    found = "links: found.links, " + ("input: found.input, " if args.include_input else "")
    inherited = "links: match.links, " + ("input: match.input, " if args.include_input else "")
    carried = "links: step.links, " + ("input: step.input, " if args.include_input else "")
    body = body.replace("(out<level6-match>)", "(out<level6-indexed-match>)")
    body = once(body, "{length: result, distance: chosen}", "{" + direct + "length: result, distance: chosen}")
    body = once(body, "{length: floor, distance: 0u64}", "{" + direct + "length: floor, distance: 0u64}")
    assert body.count("{length: 0u64, distance: 0u64}") == 2
    body = body.replace("{length: 0u64, distance: 0u64}", "{" + direct + "length: 0u64, distance: 0u64}")
    for name in ("step", "block-result", "run"):
        marker = f"<level6-indexed-{name}> := <{{"
        body = once(body, marker, marker + layouts)
    body = once(body, "level6-indexed-accept(tokens<", "level6-indexed-accept(links<[u16]:1,_>, " +
                ("input<[u8]>, " if args.include_input else "") + "tokens<")
    body = once(body, "out := {tokens: sequence/append(tokens, token)",
                "out := {" + direct + "tokens: sequence/append(tokens, token)")
    body = once(body, "level6-indexed-accept(tokens, freqs,",
                "level6-indexed-accept(next.links, " + ("next.input, " if args.include_input else "") + "tokens, freqs,")
    body = once(body, "level6-indexed-lazy(input, links, tokens, optimal-tally-increment(freqs, byte-readable(input, position))",
                ("level6-indexed-lazy(next.input, next.links, tokens, optimal-tally-increment(freqs, byte-readable(next.input, position))"
                 if args.include_input else "level6-indexed-lazy(input, next.links, tokens, optimal-tally-increment(freqs, byte-readable(input, position))"))
    body = once(body, "level6-indexed-seek(input, links, bits/wrapping-add(position, 1u64)",
                "level6-indexed-seek(" + ("match.input" if args.include_input else "input") +
                ", match.links, bits/wrapping-add(position, 1u64)")
    body = once(body, "{position: position, length: match.length, distance: match.distance}",
                "{" + inherited + "position: position, length: match.length, distance: match.distance}")
    body = once(body, "level6-indexed-lazy(input, links, tokens, counted, seen,",
                "level6-indexed-lazy(" + ("found.input" if args.include_input else "input") + ", found.links, tokens, counted, seen,")
    body = once(body, "{tokens: tokens, frequencies: counted, observations: seen, position: found.position}",
                "{" + found + "tokens: tokens, frequencies: counted, observations: seen, position: found.position}")
    body = once(body, "level6-indexed-block(input, links, step.tokens,",
                "level6-indexed-block(" + ("step.input" if args.include_input else "input") + ", step.links, step.tokens,")
    body = once(body, "{tokens: step.tokens, frequencies: step.frequencies, position: step.position}",
                "{" + carried + "tokens: step.tokens, frequencies: step.frequencies, position: step.position}")
    body = once(body, "written.bitcount, links, sequence/clear(block.tokens)", "written.bitcount, block.links, sequence/clear(block.tokens)")
    if args.include_input:
        body = once(body, "optimal-literal-counts(input, position, literals, 0u64, freqs)",
                    "optimal-literal-counts(found.input, position, literals, 0u64, freqs)")
        body = once(body, "level6-flush-adaptive(bytes, bitbuf, bitcount, input, begin, block.position,",
                    "level6-flush-adaptive(bytes, bitbuf, bitcount, block.input, begin, block.position,")
        body = once(body, "level6-indexed-blocks(input, written.bytes,", "level6-indexed-blocks(block.input, written.bytes,")
    args.destination.write_text(source[:start] + prefix + body + source[stop:])


if __name__ == "__main__":
    main()
