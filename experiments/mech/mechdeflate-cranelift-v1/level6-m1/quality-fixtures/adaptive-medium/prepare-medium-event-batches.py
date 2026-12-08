"""Parse to the next possible codebook event with a fixed match floor."""

from argparse import ArgumentParser
from pathlib import Path
import re


PHASE = """<level6-medium-scan-result> := <{history<ROW> tokens<[u64]> position<u64> discount<u64>}>

// Before the next event, the floor is fixed and consuming a match
// adds one observation. Its remaining bytes reduce the observation
// count relative to a scan of the same span as literals.
level6-medium-scan-phase(history<ROW>, input<[u8]>, tokens<[u64]>, position<u64>, end<u64>, limit<u64>, LAST_DECLfloor<u64>, discount<u64>) => (out<level6-medium-scan-result>) :=
  found := level6-medium-seek(history, input, position, end, limit, LAST_USEfloor)
  more := bits/and(found.word, 65535u64) != 0u64
  picked := (more? | true => level6-medium-lazy(found.history, input, found.position, end, found.word) | false => found)
  length := bits/shift-right-wrap(picked.word, 16u64)
  distance := bits/and(picked.word, 65535u64)
  stop := bits/wrapping-add(picked.position, length)
  recorded := (more?
    | true => level6-medium-record-match(picked.history, tokens, picked.position, length, distance)
    | false => {history: picked.history, tokens: tokens})
  skipped := (more? | true => bits/wrapping-sub(length, 1u64) | false => 0u64)
  total := bits/wrapping-add(discount, skipped)
  out := (stop < limit?
    | true => level6-medium-scan-phase(recorded.history, input, recorded.tokens, stop, end, limit, LAST_USEfloor, total)
    | false => {history: recorded.history, tokens: recorded.tokens, position: stop, discount: total}).

"""


COUNT = """// A literal or a length symbol records one observation. Sum the
// two pairs of tallies together and exclude the end-of-block symbol.
level6-medium-count-observations(history<ROW>, position<u64>, total<u64>) => (out<u64>) :=
  more := position < 288u64
  word := (more? | true => level6-medium-load-tallies(history, bits/wrapping-add(position, 1u64)) | false => 0u64)
  low := bits/and(word, 281470681808895u64)
  high := bits/and(bits/shift-right-wrap(word, 16u64), 281470681808895u64)
  next := bits/wrapping-add(total, bits/wrapping-add(low, high))
  out := (more?
    | true => level6-medium-count-observations(history, bits/wrapping-add(position, 4u64), next)
    | false => bits/wrapping-sub(bits/wrapping-add(bits/and(total, 4294967295u64), bits/shift-right-wrap(total, 32u64)), 1u64)).

"""


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("origin", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--tally-events", action="store_true")
    args = parser.parse_args()
    source = args.origin.read_text()
    begin = source.index("level6-medium-block(history<")
    end = source.index("level6-medium-reset-counts(history<", begin)
    block = source[begin:end]
    shape = re.match(r"level6-medium-block\(history<([^>]+)>", block)[1]
    assert shape in ("[u16]:1,98625", "[u16]:1,131393")
    start = block.index("  found := level6-medium-seek(")
    stop = block.index("  new := (sample?", start)
    has_last = "limit, last, floor" in block[start:stop]
    last = "last, " if has_last else ""
    phase = (PHASE.replace("ROW", shape).replace("LAST_DECL", "last<u64>, " if has_last else "")
             .replace("LAST_USE", last))
    suffix = block[stop:].replace("recorded.", "phase.")
    before = block[:start]
    scheduled = f"""  phase := level6-medium-scan-phase(history, input, tokens, position, end, limit, {last}floor - 1u64, 0u64)
  stop := phase.position
  remaining := stop < end
  consumed := bits/wrapping-sub(bits/wrapping-sub(stop, position), phase.discount)
  seen := bits/wrapping-add(observations, consumed)
  sample := remaining && (seen - old-count >= 512u64) && (stop - begin >= 5000u64) && (end - stop >= 5000u64)
"""
    if args.tally_events:
        phase = phase.replace(", discount<u64>", "").replace(" discount<u64>", "")
        phase = phase.replace("""  skipped := (more? | true => bits/wrapping-sub(length, 1u64) | false => 0u64)
  total := bits/wrapping-add(discount, skipped)
""", "")
        phase = phase.replace("floor, total)", "floor)").replace(", discount: total", "")
        phase = phase.replace("""// Before the next event, the floor is fixed and consuming a match
// adds one observation. Its remaining bytes reduce the observation
// count relative to a scan of the same span as literals.""",
                              "// Before the next event, the match floor is fixed.")
        scheduled = scheduled.replace("floor - 1u64, 0u64)", "floor - 1u64)")
        scheduled = scheduled.replace("""  consumed := bits/wrapping-sub(bits/wrapping-sub(stop, position), phase.discount)
  seen := bits/wrapping-add(observations, consumed)""",
                                      """  seen := (remaining? | true => level6-medium-count-observations(phase.history, 0u64, 0u64) | false => observations)""")
        phase = COUNT.replace("ROW", shape) + phase
    args.destination.write_text(source[:begin] + phase + before + scheduled + suffix + source[end:])


if __name__ == "__main__":
    main()
