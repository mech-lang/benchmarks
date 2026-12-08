"""Write match tokens into their proven maximum-size row."""

from argparse import ArgumentParser
from pathlib import Path


def add_used_parameter(text, name):
    start = text.index(f"{name}(")
    end = text.index("\n", start)
    signature = text[start:end]
    assert signature.count("tokens<[u64]>,") == 1, signature
    return text[:start] + signature.replace("tokens<[u64]>,", "tokens<[u64]>, used<u64>,") + text[end:]


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("origin", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-medium-record-match(history<")
    end = source.index("// A distance occupies one halfword.", start)
    section = source[start:end]

    for name in ("level6-medium-record-match", "level6-medium-write-compressed",
                 "level6-medium-price-flush", "level6-medium-scan-phase", "level6-medium-block"):
        section = add_used_parameter(section, name)
    section = once(section, "  out := {history: tallied, tokens: sequence/append(tokens, packed)}.",
                   """  ~written := tokens
  written[bits/wrapping-add(used, 1u64)] = packed
  out := {history: tallied, tokens: written}.""")
    section = once(section, "  count := sequence/length(tokens)\n  out := level6-medium-write-tokens(",
                   "  out := level6-medium-write-tokens(")
    section = once(section, "begin, tokens, words, 0u64, count).",
                   "begin, tokens, words, 0u64, used).")
    section = once(section, "sequence/length(tokens) == 0u64)", "used == 0u64)")
    section = once(section, "begin, end, tokens, priced, final", "begin, end, tokens, used, priced, final")
    section = once(section, "<level6-medium-block-result> := <{", "<level6-medium-block-result> := <{used<u64> ")
    section = once(section, "<level6-medium-scan-result> := <{", "<level6-medium-scan-result> := <{used<u64> ")
    section = once(section, "level6-medium-record-match(picked.history, tokens, picked.position",
                   "level6-medium-record-match(picked.history, tokens, used, picked.position")
    section = once(section, "  out := (stop < limit?",
                   """  next-used := (more? | true => bits/wrapping-add(used, 1u64) | false => used)
  out := (stop < limit?""")
    section = once(section, "level6-medium-scan-phase(recorded.history, input, recorded.tokens, stop,",
                   "level6-medium-scan-phase(recorded.history, input, recorded.tokens, next-used, stop,")
    section = once(section, "{history: recorded.history, tokens: recorded.tokens, position: stop",
                   "{used: next-used, history: recorded.history, tokens: recorded.tokens, position: stop")
    section = once(section, "level6-medium-scan-phase(history, input, tokens, position,",
                   "level6-medium-scan-phase(history, input, tokens, used, position,")
    section = once(section, "level6-medium-block(phase.history, input, phase.tokens, new,",
                   "level6-medium-block(phase.history, input, phase.tokens, phase.used, new,")
    section = once(section, "{history: phase.history, tokens: phase.tokens, position: stop}",
                   "{used: phase.used, history: phase.history, tokens: phase.tokens, position: stop}")
    section = once(section, "level6-medium-block(history, input, tokens, old,",
                   "level6-medium-block(history, input, tokens, 0u64, old,")
    section = once(section, "block.position, block.tokens, block.history, final)",
                   "block.position, block.tokens, block.used, block.history, final)")
    section = once(section, "sequence/clear(block.tokens), block.position,", "block.tokens, block.position,")
    section = once(section, "  tokens := sequence/with-capacity(0u64, length / 4u64)",
                   """  slots := bits/shift-right-wrap(length, 2u64)
  tokens := [0u64 | i <- 0u64..=slots, i < slots]""")
    args.destination.write_text(source[:start] + section + source[end:])


if __name__ == "__main__":
    main()
