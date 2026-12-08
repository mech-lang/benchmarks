"""Move long-block split and recheck scheduling out of the match loop."""

from argparse import ArgumentParser
from pathlib import Path


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("origin", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-indexed-block(input<")
    stop = source.index("level6-indexed-write-tokens(", start)
    block = source[start:stop]
    begin_match = block.index("  found := level6-indexed-seek(")
    end_match = block.index("  remaining := ", begin_match)
    scan = block[begin_match:end_match]
    phase = f"""// Every observation consumes at least one input byte. Before the
// next admitted event a whole match can finish with the current floor.
level6-indexed-scan-phase(input<[u8]>, links<[u16]:1,_>, tokens<[u64]>, freqs<[u32]>, observations<u64>, position<u64>, begin<u64>, limit<u64>, input-length<u64>, floor<u64>) => (out<level6-indexed-step>) :=
{scan}  out := ((step.position < limit && sequence/length(step.tokens) < 50000u64)?
    | true => level6-indexed-scan-phase(step.input, step.links, step.tokens, step.frequencies, step.observations, step.position, begin, limit, input-length, floor)
    | false => step).

"""
    block = (block[:begin_match] +
             "  step := level6-indexed-scan-phase(input, links, tokens, freqs, observations, position, begin, limit, input-length, floor)\n" +
             block[end_match:])
    args.destination.write_text(source[:start] + phase + block + source[stop:])


if __name__ == "__main__":
    main()
