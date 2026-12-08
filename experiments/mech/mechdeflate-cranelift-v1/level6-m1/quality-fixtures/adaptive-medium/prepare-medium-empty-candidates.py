"""Leave the match-refinement loop immediately after an empty search."""

from argparse import ArgumentParser
from pathlib import Path


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("origin", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-medium-resolved-probe(history<")
    end = source.index("level6-medium-resolved-probe-refine(input<", start)
    probe = source[start:end]
    signature = probe[:probe.index("  match :=")]
    sliding = "cutoff<u64>" in signature
    live = "next > cutoff" if sliding else "next != 0u64"
    next_argument = "next, cutoff," if sliding else "next,"
    probe = f"""{signature}  out := (found?
    | 0u64 => result
    | selected => (level6-medium-resolved-probe-refine(input, position, maximum, selected, best, result)?
      | refined => (bits/and(bits/shift-right-wrap(selected, 16u64), 255u64)?
        | remaining => ((remaining > 1u64 && bits/shift-right-wrap(refined, 16u64) < nice)?
          | true => (bt-word16(history[bits/wrapping-add(321u64, bits/and(selected, 65535u64))])?
            | next => ({live}?
              | true => level6-medium-resolved-probe(history, input, position, query, maximum, nice, {next_argument} bits/wrapping-sub(remaining, 1u64), refined)
              | false => refined))
          | false => refined)))).

"""
    args.destination.write_text(source[:start] + probe + source[end:])


if __name__ == "__main__":
    main()
