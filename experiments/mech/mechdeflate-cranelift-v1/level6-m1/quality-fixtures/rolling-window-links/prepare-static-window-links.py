"""Test a bounded lookahead index of sliding-window predecessor distances."""

from argparse import ArgumentParser
from pathlib import Path


INDEX = """// A distance occupies one halfword. A zero link has no previous key
// within the DEFLATE window. The positions are bounded during dispatch.
<level6-indexed-links> := <{heads<[u32]:1,65536> links<[u16]>}>

level6-indexed-insert(heads<[u32]:1,65536>, links<[u16]>, position<u64>, key<u32>) => (out<level6-indexed-links>) :=
  bucket := bits/wrapping-add(level6-reference-bucket(key, position), 1u64)
  ordinal := bits/wrapping-add(position, 1u64)
  previous := bt-word32(heads[bucket])
  distance := bits/wrapping-sub(ordinal, previous)
  kept := (previous != 0u64 && distance < 32768u64? | true => distance | false => 0u64)
  ~next := heads
  next[bucket] = bt-narrow32(ordinal)
  out := {heads: next, links: sequence/append(links, bt-narrow16(kept))}.

level6-indexed-four(heads<[u32]:1,65536>, links<[u16]>, position<u64>, word<u64>) => (out<level6-indexed-links>) :=
  a := level6-indexed-insert(heads, links, position, bt-narrow32(word))
  b := level6-indexed-insert(a.heads, a.links, bits/wrapping-add(position, 1u64), bt-narrow32(bits/shift-right-wrap(word, 8u64)))
  c := level6-indexed-insert(b.heads, b.links, bits/wrapping-add(position, 2u64), bt-narrow32(bits/shift-right-wrap(word, 16u64)))
  out := level6-indexed-insert(c.heads, c.links, bits/wrapping-add(position, 3u64), bt-narrow32(bits/shift-right-wrap(word, 24u64))).

level6-indexed-build(heads<[u32]:1,65536>, links<[u16]>, input<[u8]>, position<u64>, stop<u64>) => (out<[u16]>) :=
  more := position < stop
  large := more && stop - position >= 5u64
  next := (large?
    | true => level6-indexed-four(heads, links, position, word-readable(input, position))
    | false => (more?
      | true => level6-indexed-insert(heads, links, position, prefix-readable(input, position))
      | false => {heads: heads, links: links}))
  step := (large? | true => 4u64 | false => 1u64)
  out := (more?
    | true => level6-indexed-build(next.heads, next.links, input, bits/wrapping-add(position, step), stop)
    | false => next.links).

level6-indexed-empty-heads() => (out<[u32]:1,65536>) :=
  out := [0u32 | i <- 0u64..=65535u64].

level6-indexed-current(links<[u16]>, position<u64>) => (out<u64>) :=
  out := bt-word16(links[bits/wrapping-add(position, 1u64)]).

level6-indexed-next(links<[u16]>, position<u64>, distance<u64>) => (out<u64>) :=
  prior := bits/wrapping-sub(position, distance)
  step := level6-indexed-current(links, prior)
  next := bits/wrapping-add(step, distance)
  out := (step != 0u64 && next < 32768u64? | true => next | false => 0u64).

level6-indexed-prefix(links<[u16]>, input<[u8]>, position<u64>, key<u32>, distance<u64>, attempts<u64>) => (out<u64>) :=
  prior := bits/wrapping-sub(position, distance)
  matched := prefix-readable(input, prior) == key
  next := ((!matched && attempts > 1u64)? | true => level6-indexed-next(links, position, distance) | false => 0u64)
  out := (matched?
    | true => level6-reference-found(distance, attempts)
    | false => (next != 0u64?
      | true => level6-indexed-prefix(links, input, position, key, next, bits/wrapping-sub(attempts, 1u64))
      | false => 0u64)).

level6-indexed-suffix(links<[u16]>, input<[u8]>, position<u64>, key<u32>, tail<u64>, tail-key<u32>, distance<u64>, attempts<u64>) => (out<u64>) :=
  prior := bits/wrapping-sub(position, distance)
  ending := prefix-readable(input, bits/wrapping-add(prior, tail)) == tail-key
  matched := (ending? | true => prefix-readable(input, prior) == key | false => false)
  next := ((!matched && attempts > 1u64)? | true => level6-indexed-next(links, position, distance) | false => 0u64)
  out := (matched?
    | true => level6-reference-found(distance, attempts)
    | false => (next != 0u64?
      | true => level6-indexed-suffix(links, input, position, key, tail, tail-key, next, bits/wrapping-sub(attempts, 1u64))
      | false => 0u64)).

// Every eligible ending lies in the same window relative to the
// ending offset as its candidate start lies relative to the probe.
level6-indexed-ending(links<[u16]>, input<[u8]>, position<u64>, key<u32>, tail<u64>, distance<u64>, attempts<u64>) => (out<u64>) :=
  at := bits/wrapping-add(position, tail)
  older := level6-indexed-current(links, at)
  out := (older != 0u64?
    | true => level6-indexed-suffix(links, input, position, key, tail, prefix-readable(input, at), distance, attempts)
    | false => 0u64).

level6-indexed-search(links<[u16]>, input<[u8]>, position<u64>, key<u32>, distance<u64>, attempts<u64>, best<u64>, offset<u64>, maximum<u64>, nice<u64>) => (out<level6-match>) :=
  visit := distance != 0u64 && best < nice
  tail := bt-saturating-sub(best, 3u64)
  found := (visit?
    | true => (tail != 0u64?
      | true => level6-indexed-ending(links, input, position, key, tail, distance, attempts)
      | false => level6-indexed-prefix(links, input, position, key, distance, attempts))
    | false => 0u64)
  selected := bits/and(found, 65535u64)
  remaining := bits/shift-right-wrap(found, 16u64)
  prior := bits/wrapping-sub(position, selected)
  width := (remaining != 0u64? | true => extend-length(input, position, prior, 4u64, maximum) | false => best)
  improved := width > best
  result := (improved? | true => width | false => best)
  chosen := (improved? | true => selected | false => offset)
  next := ((result < nice && remaining > 1u64)? | true => level6-indexed-next(links, position, selected) | false => 0u64)
  out := (next != 0u64?
    | true => level6-indexed-search(links, input, position, key, next, bits/wrapping-sub(remaining, 1u64), result, chosen, maximum, nice)
    | false => {length: result, distance: chosen}).

level6-indexed-probe(links<[u16]>, input<[u8]>, position<u64>, input-length<u64>, floor<u64>, attempts<u64>) => (out<level6-match>) :=
  maximum := bt-minimum(input-length - position, 258u64)
  distance := (maximum >= 5u64? | true => level6-indexed-current(links, position) | false => 0u64)
  out := (distance != 0u64?
    | true => level6-indexed-search(links, input, position, prefix-readable(input, position), distance, attempts, floor, 0u64, maximum, bt-minimum(maximum, 65u64))
    | false => {length: floor, distance: 0u64}).

"""


PARSER = """<level6-indexed-step> := <{tokens<[u64]> frequencies<[u32]> observations<u64> position<u64>}>
<level6-indexed-block-result> := <{tokens<[u64]> frequencies<[u32]> position<u64>}>
<level6-indexed-run> := <{position<u64> length<u64> distance<u64>}>

level6-indexed-lazy(input<[u8]>, links<[u16]>, tokens<[u64]>, freqs<[u32]>, observations<u64>, position<u64>, begin<u64>, input-length<u64>, length<u64>, distance<u64>) => (out<level6-indexed-step>) :=
  nice := bt-minimum(input-length - position, 65u64)
  floor := ((distance <= 4u64 && length != 4u64)? | true => length | false => length - 1u64)
  next := (length < nice?
    | true => level6-indexed-probe(links, input, position + 1u64, input-length, floor, 17u64)
    | false => {length: 0u64, distance: 0u64})
  defer := level6-reference-prefers-next(length, distance, next.length, next.distance)
  out := (defer?
    | true => level6-indexed-lazy(input, links, tokens, optimal-tally-increment(freqs, byte-readable(input, position)), observations + 1u64, position + 1u64, begin, input-length, next.length, next.distance)
    | false => level6-indexed-accept(tokens, freqs, observations, position, begin, length, distance)).

level6-indexed-accept(tokens<[u64]>, freqs<[u32]>, observations<u64>, position<u64>, begin<u64>, length<u64>, distance<u64>) => (out<level6-indexed-step>) :=
  at := position - begin
  token := bits/or(bits/shift-left-wrap(at, 25u64), bits/or(bits/shift-left-wrap(distance, 9u64), length))
  counted := optimal-packed-tally-match(freqs, length, distance, deflate-table-length-slots, deflate-table-offset-slots)
  out := {tokens: sequence/append(tokens, token), frequencies: counted, observations: observations + 1u64, position: position + length}.

level6-indexed-seek(input<[u8]>, links<[u16]>, position<u64>, stop<u64>, input-length<u64>, minimum<u64>) => (out<level6-indexed-run>) :=
  more := position < stop
  match := (more?
    | true => level6-indexed-probe(links, input, position, input-length, minimum - 1u64, 35u64)
    | false => {length: 0u64, distance: 0u64})
  found := more && (match.length >= minimum)
  out := ((more && !found)?
    | true => level6-indexed-seek(input, links, position + 1u64, stop, input-length, minimum)
    | false => {position: position, length: match.length, distance: match.distance}).

"""


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def copy_blocks(source):
    block = source[source.index("level6-reference-block(input<"):source.index("// The clamped reference minimum")]
    outer = source[source.index("level6-reference-blocks(input<"):source.index("level6-sampled-anchor-count(used<")]
    block = block.replace("level6-reference-block(", "level6-indexed-block(").replace("<level6-parsed-block>", "<level6-indexed-block-result>")
    block = block.replace("history<[u16]:1,98304>", "links<[u16]>").replace("level6-reference-seek(input, history,", "level6-indexed-seek(input, links,")
    block = block.replace("level6-reference-lazy(input, found.history,", "level6-indexed-lazy(input, links,")
    block = block.replace("{history: found.history, tokens:", "{tokens:").replace("{history: step.history, tokens:", "{tokens:")
    block = block.replace("level6-indexed-block(input, step.history,", "level6-indexed-block(input, links,")
    outer = outer.replace("level6-reference-blocks(", "level6-indexed-blocks(").replace("level6-reference-compress(", "level6-indexed-compress(")
    outer = outer.replace("level6-reference-block(input, history,", "level6-indexed-block(input, links,")
    outer = outer.replace("history<[u16]:1,98304>", "links<[u16]>").replace("block.history, sequence/clear", "links, sequence/clear")
    outer = once(outer, "  history := level6-zero-history()", """  stop := length - 3u64
  empty := sequence/with-capacity(0u16, stop)
  links := level6-indexed-build(level6-indexed-empty-heads(), empty, input, 0u64, stop)""")
    return block + once(outer, "0u64, 0u64, history, tokens", "0u64, 0u64, links, tokens")


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--direct-write", action="store_true")
    cli.add_argument("--two-windows", action="store_true")
    cli.add_argument("--bias-heads", action="store_true")
    cli.add_argument("--conditional-seed", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    marker = "level6-reference-compress-mixed(input<[u8]>"
    source = once(source, marker, INDEX + PARSER + copy_blocks(source) + marker)
    source = once(source, "      | false => level6-reference-compress(input, output)))).", """      | false => (length <= 1048576u64?
        | true => level6-indexed-compress(input, output)
        | false => level6-reference-compress(input, output))))).""")
    if args.two_windows:
        source = once(source, "      | false => (length <= 1048576u64?",
                      "      | false => (length >= 65536u64 && length <= 1048576u64?")
    if args.direct_write:
        source = once(source, "  out := {heads: next, links: sequence/append(links, bt-narrow16(kept))}.",
                      """  ~written := links
  written[ordinal] = bt-narrow16(kept)
  out := {heads: next, links: written}.""")
        source = once(source, "  empty := sequence/with-capacity(0u16, stop)",
                      "  empty := [0u16 | i <- 0u64..=stop, i < stop]")
    if args.bias_heads:
        if not args.direct_write:
            cli.error("Biased heads need the initialized distance row")
        first = source.index("level6-indexed-insert(heads<")
        last = source.index("level6-indexed-current(links<", first)
        index = source[first:last]
        index = once(index, "level6-reference-bucket(key, position)", "lz-hash(key, 16u64)")
        index = once(index, "  ordinal := bits/wrapping-add(position, 1u64)", "  ordinal := bits/wrapping-add(position, 32768u64)")
        index = once(index, "previous != 0u64 && distance < 32768u64", "distance < 32768u64")
        index = once(index, "written[ordinal]", "written[bits/wrapping-add(position, 1u64)]")
        if args.conditional_seed:
            seeded = "  out := [((i == 0u64)? | true => 32768u32 | false => 0u32) | i <- 0u64..=65535u64]."
        else:
            seeded = """  out := [0u32 | i <- 0u64..=65535u64].

level6-indexed-seeded-heads() => (out<[u32]:1,65536>) :=
  ~seeded := level6-indexed-empty-heads()
  seeded[1u64] = 32768u32
  out := seeded."""
        index = once(index, "  out := [0u32 | i <- 0u64..=65535u64].", seeded)
        source = source[:first] + index + source[last:]
        head_function = "level6-indexed-empty-heads" if args.conditional_seed else "level6-indexed-seeded-heads"
        source = once(source, "level6-indexed-build(level6-indexed-empty-heads(), empty, input, 0u64, stop)",
                      f"level6-indexed-build({head_function}(), empty, input, 1u64, stop)")
    args.destination.write_text(source)


if __name__ == "__main__":
    main()
