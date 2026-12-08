"""Write the large parser's matches to an indexed token row."""

from argparse import ArgumentParser
from pathlib import Path


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def add_used_parameter(text, name):
    start = text.index(f"\n{name}(") + 1
    end = text.index("\n", start)
    signature = once(text[start:end], "tokens<[u64]>,", "tokens<[u64]>, used<u64>,")
    return text[:start] + signature + text[end:]


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("origin", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    source = args.origin.read_text()
    start = source.index("<level6-indexed-step>")
    end = source.index("level6-reference-compress-mixed(", start)
    section = source[start:end]
    for name in ("level6-indexed-lazy", "level6-indexed-accept", "level6-indexed-scan-phase",
                 "level6-indexed-block", "level6-indexed-write-compressed", "level6-indexed-flush-adaptive"):
        section = add_used_parameter(section, name)
    section = once(section, "<level6-indexed-step> := <{", "<level6-indexed-step> := <{used<u64> ")
    section = once(section, "<level6-indexed-block-result> := <{", "<level6-indexed-block-result> := <{used<u64> ")
    section = once(section, "level6-indexed-lazy(next.input, next.links, tokens,",
                   "level6-indexed-lazy(next.input, next.links, tokens, used,")
    section = once(section, "level6-indexed-accept(next.links, next.input, tokens,",
                   "level6-indexed-accept(next.links, next.input, tokens, used,")
    section = once(section, """  out := {links: links, input: input, tokens: sequence/append(tokens, token), frequencies: counted, observations: observations + 1u64, position: position + length}.""",
                   """  next := bits/wrapping-add(used, 1u64)
  ~written := tokens
  written[next] = token
  out := {used: next, links: links, input: input, tokens: written, frequencies: counted, observations: observations + 1u64, position: position + length}.""")
    section = once(section, "level6-indexed-lazy(found.input, found.links, tokens,",
                   "level6-indexed-lazy(found.input, found.links, tokens, used,")
    section = once(section, "{links: found.links, input: found.input, tokens: tokens,",
                   "{used: used, links: found.links, input: found.input, tokens: tokens,")
    assert section.count("sequence/length(step.tokens) < 50000u64") == 2
    section = section.replace("sequence/length(step.tokens) < 50000u64", "step.used < 50000u64")
    section = once(section, "level6-indexed-scan-phase(step.input, step.links, step.tokens,",
                   "level6-indexed-scan-phase(step.input, step.links, step.tokens, step.used,")
    section = once(section, "level6-indexed-scan-phase(input, links, tokens, freqs,",
                   "level6-indexed-scan-phase(input, links, tokens, used, freqs,")
    section = once(section, "level6-indexed-block(step.input, step.links, step.tokens,",
                   "level6-indexed-block(step.input, step.links, step.tokens, step.used,")
    section = once(section, "{links: step.links, input: step.input, tokens: step.tokens,",
                   "{used: step.used, links: step.links, input: step.input, tokens: step.tokens,")
    section = once(section, "  count := sequence/length(tokens)\n  out := ((count >= 1024u64)?",
                   "  out := ((used >= 1024u64)?")
    section = once(section, "tokens, words, count)", "tokens, words, used)")
    section = once(section, "tokens, words, 0u64, count)).", "tokens, words, 0u64, used)).")
    section = once(section, "sequence/length(tokens) == 0u64)", "used == 0u64)")
    section = once(section, "begin, end, tokens, codes, fixed,", "begin, end, tokens, used, codes, fixed,")
    section = once(section, "level6-indexed-block(input, links, tokens, initial,",
                   "level6-indexed-block(input, links, tokens, 0u64, initial,")
    section = once(section, "block.position, block.tokens, block.frequencies, fixed,", "block.position, block.tokens, block.used, block.frequencies, fixed,")
    section = once(section, "sequence/clear(block.tokens), fixed,", "block.tokens, fixed,")
    section = once(section, "  tokens := sequence/with-capacity(0u64, bt-minimum(length / 3u64, 50000u64))",
                   """  slots := bt-minimum(length / 3u64, 50000u64)
  tokens := [0u64 | i <- 0u64..=slots, i < slots]""")
    args.destination.write_text(source[:start] + section + source[end:])


if __name__ == "__main__":
    main()
