"""Advance the original chain with a packed window and attempt check."""

from argparse import ArgumentParser
from pathlib import Path


PACK = """// The low half holds the distance. The high half holds the number of
// attempts after this candidate. Adding a halfword step cannot carry
// out of the low half. On failure bit 15 marks an expired distance and
// bit 31 marks an exhausted attempt count.
level6-indexed-walk-start(distance<u64>, attempts<u64>) => (out<u32>) :=
  rest := bits/wrapping-sub(attempts, 1u64)
  out := bt-narrow32(bits/or(distance, bits/shift-left-wrap(rest, 16u64))).

level6-indexed-walk-next(packed<u32>, gap<u64>) => (out<u32>) :=
  step := bits/wrapping-add(bt-word32(packed), gap)
  out := bt-narrow32(bits/wrapping-sub(step, 65536u64)).

level6-indexed-walk-live(packed<u32>) => (out<bool>) :=
  out := bits/and(bt-word32(packed), 2147516416u64) == 0u64.

level6-indexed-walk-result(packed<u32>) => (out<u64>) :=
  out := bits/wrapping-add(bt-word32(packed), 65536u64).

"""


def walk(kind, carry):
    suffix = kind == "suffix"
    name = f"level6-indexed-packed-{kind}"
    coordinate = "prior" if carry else "position"
    prior = "" if carry else "  prior := bits/wrapping-sub(position, bits/and(bt-word32(packed), 65535u64))\n"
    next_coord = "bits/wrapping-sub(prior, gap)" if carry else "position"
    arg_tail = ", tail<u64>, tail-key<u32>" if suffix else ""
    call_tail = ", tail, tail-key" if suffix else ""
    match = ("level6-indexed-suffix-equals(input, prior, key, tail, tail-key)" if suffix else
             "prefix-readable(input, prior) == key")
    begin = "bits/wrapping-sub(position, distance)" if carry else "position"
    return f"""{name}(links<[u16]:1,_>, input<[u8]>, {coordinate}<u64>, key<u32>{arg_tail}, packed<u32>) => (out<u64>) :=
{prior}  out := ({match}?
    | true => level6-indexed-walk-result(packed)
    | false => (level6-indexed-current(links, prior)?
      | gap => (level6-indexed-walk-next(packed, gap)?
        | next => (level6-indexed-walk-live(next)?
          | true => {name}(links, input, {next_coord}, key{call_tail}, next)
          | false => 0u64)))).

level6-indexed-{kind}(links<[u16]:1,_>, input<[u8]>, position<u64>, key<u32>{arg_tail}, distance<u64>, attempts<u64>) => (out<u64>) :=
  out := {name}(links, input, {begin}, key{call_tail}, level6-indexed-walk-start(distance, attempts)).

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--carry-address", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    begin = source.index("level6-indexed-prefix(links<")
    middle = source.index("level6-indexed-suffix-equals(input<", begin)
    suffix = source.index("level6-indexed-suffix(links<", middle)
    end = source.index("// Every eligible ending", suffix)
    body = PACK + walk("prefix", args.carry_address) + source[middle:suffix] + walk("suffix", args.carry_address)
    args.destination.write_text(source[:begin] + body + source[end:])


if __name__ == "__main__":
    main()
