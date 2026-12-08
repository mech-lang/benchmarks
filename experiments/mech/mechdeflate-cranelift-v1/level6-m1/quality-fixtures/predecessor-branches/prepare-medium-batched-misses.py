"""Count a group of literals together when all their predecessor links are zero."""

from argparse import ArgumentParser
from pathlib import Path


def misses(batch, consume_counted):
    comparisons = []
    for index in range(1, batch):
        comparisons.append(f"bt-word16(history[bits/wrapping-add(slot, {index}u64)])")
    packed = comparisons[0]
    for operand in comparisons[1:]:
        packed = f"bits/or({packed}, {operand})"
    tally = []
    for index in range(batch):
        at = f"bits/and(bits/shift-right-wrap(word, {8 * index}u64), 255u64)" if index else "bits/and(word, 255u64)"
        incoming = "history" if index == 0 else f"lane-{index - 1}"
        destination = "out" if index == batch - 1 else f"lane-{index}"
        tally.append(f"  {destination} := level6-medium-increment({incoming}, {at})")
    counters = "\n".join(tally)
    finished = "counted" if consume_counted else "history"
    return f"""// A zero predecessor link makes that position a literal irrespective of
// the match floor. Advance only when every position would be probed.
level6-medium-miss-group(history<[u16]:1,75856>, slot<u64>) => (out<bool>) :=
  out := {packed} == 0u64.

level6-medium-tally-group(history<[u16]:1,75856>, word<u64>) => (out<[u16]:1,75856>) :=
{counters}.

level6-medium-seek(history<[u16]:1,75856>, input<[u8]>, position<u64>, end<u64>, minimum<u64>) => (out<level6-medium-seek-result>) :=
  available := end - position
  more := available >= 5u64
  slot := bits/wrapping-add(65537u64, position)
  node := (more? | true => bt-word16(history[slot]) | false => 0u64)
  group := ((node == 0u64 && available >= {batch + 4}u64)? | true => level6-medium-miss-group(history, slot) | false => false)
  probe := (node != 0u64?
    | true => level6-medium-probe-live(history, input, position, bt-minimum(available, 258u64), minimum - 1u64, 35u64, node)
    | false => 0u64)
  missed := more && bits/and(probe, 65535u64) == 0u64
  counted := (group?
    | true => level6-medium-tally-group(history, bt-word32(prefix-readable(input, position)))
    | false => (missed? | true => level6-medium-increment(history, byte-readable(input, position)) | false => history))
  step := (group? | true => {batch}u64 | false => 1u64)
  out := (missed?
    | true => level6-medium-seek(counted, input, position + step, end, minimum)
    | false => {{history: (more? | true => {finished} | false => level6-medium-tally-tail({finished}, input, position, end)), position: position, word: probe}}).

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--batch", type=int, default=4, choices=(2, 4))
    cli.add_argument("--consume-counted", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-medium-seek(history<")
    end = source.index("level6-medium-lazy(history<", start)
    args.destination.write_text(source[:start] + misses(args.batch, args.consume_counted) + source[end:])


if __name__ == "__main__":
    main()
