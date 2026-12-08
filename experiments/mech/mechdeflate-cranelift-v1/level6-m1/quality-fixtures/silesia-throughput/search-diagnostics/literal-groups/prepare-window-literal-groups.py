"""Skip positions whose prepared links cannot produce a Level 6 match."""

from argparse import ArgumentParser
from pathlib import Path
import re


DIRECT = """level6-window-four-links(links<[u16]:1,98304>, slot<u64>) => (out<u64>) :=
  a := bt-word16(links[slot])
  b := bt-word16(links[bits/wrapping-add(slot, 1u64)])
  c := bt-word16(links[bits/wrapping-add(slot, 2u64)])
  d := bt-word16(links[bits/wrapping-add(slot, 3u64)])
  low := bits/or(a, bits/shift-left-wrap(b, 16u64))
  high := bits/or(c, bits/shift-left-wrap(d, 16u64))
  out := bits/or(low, bits/shift-left-wrap(high, 32u64)).

// Subtract 8193 in each halfword. The high bits prevent a borrow
// from crossing from one distance to the next.
level6-window-active-short(word<u64>) => (out<u64>) :=
  flags := 9223512776490647552u64
  fit := bits/wrapping-sub(bits/or(word, flags), 2306159673394405377u64)
  out := bits/and(bits/not(bits/or(fit, word)), flags).

level6-window-literal-gap(links<[u16]:1,98304>, position<u64>, floor<u64>) => (out<u64>) :=
  long := level6-window-four-links(links, level6-window-slot4(position))
  active := bits/and(bits/not(long), 9223512776490647552u64)
  combined := ((floor < 3u64 && bits/and(active, 32768u64) == 0u64)?
    | true => bits/or(active, level6-window-active-short(level6-window-four-links(links, level6-window-slot3(position))))
    | false => active)
  out := bits/shift-right-wrap(bits/trailing-zeros(combined), 4u64).

"""

CACHED = """level6-window-group-slot(position<u64>) => (out<u64>) :=
  out := bits/wrapping-add(98305u64, bits/shift-right-wrap(bits/and(position, 65535u64), 2u64)).

level6-window-literal-gap(links<[u16]:1,114688>, position<u64>, floor<u64>) => (out<u64>) :=
  lane := bits/and(position, 3u64)
  word := bt-word16(links[level6-window-group-slot(position)])
  active := (floor < 3u64? | true => word | false => bits/and(word, 170u64))
  later := bits/shift-right-wrap(active, bits/wrapping-mul(lane, 2u64))
  out := bt-minimum(4u64 - lane, bits/shift-right-wrap(bits/trailing-zeros(later), 1u64)).

"""

TALLY = """level6-window-tally-group(freqs<[u32]>, word<u64>, count<u64>) => (out<[u32]>) :=
  a := optimal-tally-increment(freqs, bits/and(word, 255u64))
  b := (count > 1u64? | true => optimal-tally-increment(a, bits/and(bits/shift-right-wrap(word, 8u64), 255u64)) | false => a)
  c := (count > 2u64? | true => optimal-tally-increment(b, bits/and(bits/shift-right-wrap(word, 16u64), 255u64)) | false => b)
  out := (count > 3u64? | true => optimal-tally-increment(c, bits/shift-right-wrap(word, 24u64)) | false => c).

"""

LITERAL = """// The current failed probe contributes its literal. A prepared group can
// rule out further matches before the next split or minimum recalculation.
level6-window-literal-step(input<[u8]>, links<[u16]:1,@ROWS@>, through<u64>, freqs<[u32]>, position<u64>, stop<u64>, floor<u64>) => (out<level6-literal-run>) :=
  counted := optimal-tally-increment(freqs, byte-readable(input, position))
  after := bits/wrapping-add(position, 1u64)
  limit := bt-minimum(through, stop)
  span := after >= 32768u64 && after <= limit && bits/wrapping-sub(limit, after) >= 4u64@WRAP@
  skip := (span? | true => level6-window-literal-gap(links, after, floor) | false => 0u64)
  next := (skip != 0u64? | true => level6-window-tally-group(counted, bt-word32(prefix-readable(input, after)), skip) | false => counted)
  out := {frequencies: next, position: bits/wrapping-add(after, skip), word: 0u64}.

"""


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def cache_distances(source):
    source, labels = re.subn(r"\b(links|link-row)<\[u16\]:1,98304>", r"\1<[u16]:1,114688>", source)
    assert labels >= 20
    marker = "level6-seeded-history(seed<bool>)"
    source = once(source, marker, """level6-window-zero-links() => (out<[u16]:1,114688>) :=
  out := [0u16 | i <- 0u64..=114687u64].

""" + marker)
    source = once(source, "out := {heads: heads, links: level6-window-zero-row(), through: through}.",
                  "out := {heads: heads, links: level6-window-zero-links(), through: through}.")

    start = source.index("level6-window-index-key(heads<")
    end = source.index("level6-window-fill-group(heads<", start)
    scalar, grouped = source[start:end].split("level6-window-index-group(heads<", 1)
    signature = scalar.split(" :=\n", 1)[0]
    scalar = once(scalar, signature, signature.replace("index-key", "index-entry")
                  .replace("<level6-window-rows>", "<level6-window-entry>"))
    scalar = once(scalar, """  distances[level6-window-slot4(position)] = bt-narrow16(bits/wrapping-sub(ordinal, previous4))
  distances[level6-window-slot3(position)] = bt-narrow16(bits/wrapping-sub(ordinal, previous3))
  out := {heads: indexed, links: distances}.""", """  d4 := bt-narrow16(bits/wrapping-sub(ordinal, previous4))
  d3 := bt-narrow16(bits/wrapping-sub(ordinal, previous3))
  distances[level6-window-slot4(position)] = d4
  distances[level6-window-slot3(position)] = d3
  long := (bt-word16(d4) < 32768u64? | true => 2u64 | false => 0u64)
  short := (bt-word16(d3) <= 8192u64? | true => 1u64 | false => 0u64)
  out := {heads: indexed, links: distances, activity: bits/or(long, short)}.""")
    scalar = "<level6-window-entry> := <{heads<[u16]:1,98304> links<[u16]:1,114688> activity<u64>}>\n\n" + scalar
    scalar += signature + """ :=
  entry := level6-window-index-entry(heads, links, position, key)
  out := {heads: entry.heads, links: entry.links}.

"""
    grouped = "level6-window-index-group(heads<" + grouped.replace("level6-window-index-key(", "level6-window-index-entry(")
    grouped = once(grouped, "  out := level6-window-index-entry(c.heads, c.links, "
                   "bits/wrapping-add(position, 3u64), bits/shift-right-wrap(word, 24u64)).", """  d := level6-window-index-entry(c.heads, c.links, bits/wrapping-add(position, 3u64), bits/shift-right-wrap(word, 24u64))
  first := bits/or(a.activity, bits/shift-left-wrap(b.activity, 2u64))
  last := bits/or(bits/shift-left-wrap(c.activity, 4u64), bits/shift-left-wrap(d.activity, 6u64))
  ~indexed := d.links
  indexed[level6-window-group-slot(position)] = bt-narrow16(bits/or(first, last))
  out := {heads: d.heads, links: indexed}.""")
    source = source[:start] + scalar + grouped + source[end:]
    return once(source, "  four := left >= 4u64\n  indexed := (four?",
                "  four := left >= 4u64 && bits/and(position, 3u64) == 0u64\n  indexed := (four?")


def transform(source, cached):
    if cached:
        source = cache_distances(source)
    # All four sampled links must belong to the same prepared ring segment.
    wrap = "" if cached else " && bits/and(after, 32767u64) <= 32764u64"
    rows = "114688" if cached else "98304"
    support = (CACHED if cached else DIRECT) + TALLY + LITERAL.replace("@ROWS@", rows).replace("@WRAP@", wrap)
    marker = "// Positions before the phase limit have their predecessor distances."
    source = once(source, marker, support + marker)
    before = """  out := (miss?
    | true => level6-window-seek(input, links, through, optimal-tally-increment(freqs, byte-readable(input, position)), bits/wrapping-add(position, 1u64), stop, input-length, floor)
    | false => {frequencies: freqs, position: position, word: word})."""
    after = """  step := (miss?
    | true => level6-window-literal-step(input, links, through, freqs, position, stop, floor)
    | false => {frequencies: freqs, position: position, word: word})
  out := (miss?
    | true => level6-window-seek(input, links, through, step.frequencies, step.position, stop, input-length, floor)
    | false => step)."""
    return once(source, before, after)


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--cached", action="store_true")
    args = cli.parse_args()
    text = transform(args.source.read_text(), args.cached)
    with args.output.open("x") as output:
        output.write(text)


if __name__ == "__main__":
    main()
