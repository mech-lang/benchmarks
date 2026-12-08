"""Carry a sliding-window match in one word through seek and lazy parsing."""

from argparse import ArgumentParser
from pathlib import Path


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def pack_results(source):
    begin = source.index("// A distance occupies one halfword.")
    end = source.index("level6-reference-compress-mixed(input<", begin)
    section = source[begin:end]
    assert section.count("(out<level6-match>)") == 2
    section = section.replace("(out<level6-match>)", "(out<u64>)")
    section = once(section, "| false => {length: result, distance: chosen}",
                   "| false => bits/or(bits/shift-left-wrap(result, 16u64), chosen)")
    section = once(section, "| false => {length: floor, distance: 0u64}", "| false => 0u64")
    section = section.replace("position<u64> length<u64> distance<u64>}>", "position<u64> word<u64>}>")
    section = once(section, "input-length<u64>, length<u64>, distance<u64>) => (out<level6-indexed-step>) :=\n  nice :=",
                   """input-length<u64>, word<u64>) => (out<level6-indexed-step>) :=
  length := bits/shift-right-wrap(word, 16u64)
  distance := bits/and(word, 65535u64)
  nice :=""")
    section = once(section, "  defer := level6-reference-prefers-next(length, distance, next.length, next.distance)",
                   "  defer := level6-reference-prefers-next(length, distance, bits/shift-right-wrap(next, 16u64), bits/and(next, 65535u64))")
    section = once(section, "begin, input-length, next.length, next.distance)", "begin, input-length, next)")
    assert section.count("| false => {length: 0u64, distance: 0u64}") == 2
    section = section.replace("| false => {length: 0u64, distance: 0u64}", "| false => 0u64")
    section = once(section, "  found := more && (match.length >= minimum)", "  found := bits/and(match, 65535u64) != 0u64")
    section = once(section, "position: position, length: match.length, distance: match.distance}", "position: position, word: match}")
    section = section.replace("found.position < stop && found.distance == 0u64", "found.position < stop && bits/and(found.word, 65535u64) == 0u64")
    section = section.replace("position: found.position, length: found.length, distance: found.distance}", "position: found.position, word: found.word}")
    section = once(section, "  step := ((found.length >= floor)?", "  step := ((bits/and(found.word, 65535u64) != 0u64)?")
    section = once(section, "begin, input-length, found.length, found.distance)", "begin, input-length, found.word)")
    return source[:begin] + section + source[end:]


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    args.destination.write_text(pack_results(args.origin.read_text()))


if __name__ == "__main__":
    main()
