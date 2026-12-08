"""Precompute fixed-size batches of predecessor distances into a reusable ring."""

from argparse import ArgumentParser
from pathlib import Path


def once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


FIELDS = "heads<[u32]:1,65536> links<[u16]:1,65536> filled<u64> safe<u64>"
STATE = "heads: heads, links: links, filled: filled, safe: safe"


def arguments(variable=None):
    prefix = f"{variable}." if variable else ""
    return ", ".join(prefix + field for field in ("heads", "links", "filled", "safe"))


def fields_from(variable):
    return ", ".join(f"{field}: {variable}.{field}" for field in ("heads", "links", "filled", "safe"))


REFILL = """// A preferred match is at most 65 bytes, so an improving ending word
// starts within the next 61 positions. Delay probes near the end of an
// indexed batch until the next batch is ready. Keep those deferrals
// inside the literal scan so they never change block split decisions.
<level6-indexed-state> := <{heads<[u32]:1,65536> links<[u16]:1,65536> filled<u64> safe<u64>}>

level6-indexed-empty-links() => (out<[u16]:1,65536>) :=
  out := [0u16 | i <- 0u64..=65535u64].

level6-indexed-refill(heads<[u32]:1,65536>, links<[u16]:1,65536>, filled<u64>, input<[u8]>, input-length<u64>) => (out<level6-indexed-state>) :=
  end := bits/wrapping-sub(input-length, 3u64)
  stop := bt-minimum(end, bits/wrapping-add(filled, @BATCH@u64))
  index := level6-indexed-build(heads, links, input, filled, stop)
  safe := (stop == end? | true => input-length | false => bits/wrapping-sub(stop, 64u64))
  out := {heads: index.heads, links: index.links, filled: stop, safe: safe}.

level6-indexed-ready(@PARAMETERS@, input<[u8]>, at<u64>, input-length<u64>) => (out<level6-indexed-state>) :=
  out := (at >= safe && at < input-length?
    | true => level6-indexed-refill(heads, links, filled, input, input-length)
    | false => {@STATE@}).

"""


SEEK = """<level6-indexed-scan> := <{@FIELDS@ position<u64> length<u64> distance<u64>}>

level6-indexed-scan(input<[u8]>, @PARAMETERS@, position<u64>, stop<u64>, input-length<u64>, minimum<u64>) => (out<level6-indexed-scan>) :=
  ready := level6-indexed-ready(@ARGUMENTS@, input, position, input-length)
  limit := bt-minimum(stop, ready.safe)
  found := level6-indexed-seek(input, ready.links, position, limit, input-length, minimum)
  out := ((found.position < stop && found.distance == 0u64)?
    | true => level6-indexed-scan(input, @READY_ARGUMENTS@, found.position, stop, input-length, minimum)
    | false => {@READY_FIELDS@, position: found.position, length: found.length, distance: found.distance}).

"""


def make_rolling(source, batch, minimum, tuned, conditional_seed):
    parameters = FIELDS.replace("> ", ">, ")
    begin = source.index("// A distance occupies one halfword.")
    end = source.index("level6-reference-compress-mixed(input<", begin)
    section = source[begin:end].replace("links<[u16]>", "links<[u16]:1,65536>")
    section = once(section, "  written[ordinal] = bt-narrow16(kept)",
                   "  written[bits/wrapping-add(bits/and(position, 65535u64), 1u64)] = bt-narrow16(kept)")
    section = once(section, "stop<u64>) => (out<[u16]>) :=", "stop<u64>) => (out<level6-indexed-links>) :=")
    section = once(section, "    | false => next.links).", "    | false => next).")
    section = once(section, "  out := bt-word16(links[bits/wrapping-add(position, 1u64)]).",
                   "  out := bt-word16(links[bits/wrapping-add(bits/and(position, 65535u64), 1u64)]).")
    refill = REFILL.replace("@BATCH@", str(batch)).replace("@PARAMETERS@", parameters).replace("@STATE@", STATE)
    section = once(section, "level6-indexed-current(links<", refill + "level6-indexed-current(links<")
    section = once(section, "<level6-indexed-step> := <{tokens", "<level6-indexed-step> := <{" + FIELDS + " tokens")
    section = once(section, "<level6-indexed-block-result> := <{tokens", "<level6-indexed-block-result> := <{" + FIELDS + " tokens")
    section = once(section, "level6-indexed-lazy(input<[u8]>, links<[u16]:1,65536>", "level6-indexed-lazy(input<[u8]>, " + parameters)
    section = once(section, """  next := (length < nice?
    | true => level6-indexed-probe(links, input, position + 1u64, input-length, floor, 17u64)""", f"""  look := length < nice
  later := bits/wrapping-add(position, 1u64)
  ready := (look? | true => level6-indexed-ready({arguments()}, input, later, input-length) | false => {{{STATE}}})
  next := (look?
    | true => level6-indexed-probe(ready.links, input, later, input-length, floor, 17u64)""")
    section = once(section, "level6-indexed-lazy(input, links, tokens, optimal-tally-increment", f"level6-indexed-lazy(input, {arguments('ready')}, tokens, optimal-tally-increment")
    section = once(section, "level6-indexed-accept(tokens, freqs", f"level6-indexed-accept({arguments('ready')}, tokens, freqs")
    section = once(section, "level6-indexed-accept(tokens<[u64]>", f"level6-indexed-accept({parameters}, tokens<[u64]>")
    section = once(section, "  out := {tokens: sequence/append(tokens, token)", f"  out := {{{STATE}, tokens: sequence/append(tokens, token)")
    seek = SEEK.replace("@FIELDS@", FIELDS).replace("@PARAMETERS@", parameters).replace("@ARGUMENTS@", arguments())
    seek = seek.replace("@READY_ARGUMENTS@", arguments("ready")).replace("@READY_FIELDS@", fields_from("ready"))
    section = once(section, "level6-indexed-block(input<[u8]>, links<[u16]:1,65536>", seek + "level6-indexed-block(input<[u8]>, " + parameters)
    section = once(section, "  found := level6-indexed-seek(input, links, position, limit, input-length, floor)",
                   f"  found := level6-indexed-scan(input, {arguments()}, position, limit, input-length, floor)")
    section = once(section, "level6-indexed-lazy(input, links, tokens, counted,", f"level6-indexed-lazy(input, {arguments('found')}, tokens, counted,")
    section = once(section, "    | false => {tokens: tokens, frequencies: counted, observations: seen, position: found.position}",
                   f"    | false => {{{fields_from('found')}, tokens: tokens, frequencies: counted, observations: seen, position: found.position}}")
    section = once(section, "level6-indexed-block(input, links, step.tokens,", f"level6-indexed-block(input, {arguments('step')}, step.tokens,")
    section = once(section, "    | false => {tokens: step.tokens, frequencies: step.frequencies, position: step.position}",
                   f"    | false => {{{fields_from('step')}, tokens: step.tokens, frequencies: step.frequencies, position: step.position}}")
    section = once(section, "bitcount<u64>, links<[u16]:1,65536>, tokens<[u64]>", f"bitcount<u64>, {parameters}, tokens<[u64]>")
    section = once(section, "level6-indexed-block(input, links, tokens,", f"level6-indexed-block(input, {arguments()}, tokens,")
    section = once(section, "written.bitcount, links, sequence/clear(block.tokens)", f"written.bitcount, {arguments('block')}, sequence/clear(block.tokens)")
    section = once(section, """  stop := length - 3u64
  empty := [0u16 | i <- 0u64..=stop, i < stop]
  links := level6-indexed-build(level6-indexed-empty-heads(), empty, input, 0u64, stop)""", """  heads := level6-indexed-empty-heads()
  links := level6-indexed-empty-links()""")
    section = once(section, "0u64, 0u64, links, tokens, fixed", "0u64, 0u64, heads, links, 0u64, 0u64, tokens, fixed")
    if tuned:
        section = tune_index(section, batch, conditional_seed)
    source = source[:begin] + section + source[end:]
    if minimum > 10000:
        source = once(source, "      | false => (length <= 1048576u64?",
                      f"      | false => (length >= {minimum}u64 && length <= 1048576u64?")
    return source


def tune_index(section, batch, conditional_seed):
    assert batch in (4096, 8192, 16384, 32768)
    if batch == 32768:
        section = section.replace("[u16]:1,65536", "[u16]:1,131072")
        section = once(section, "  out := [0u16 | i <- 0u64..=65535u64].", "  out := [0u16 | i <- 0u64..=131071u64].")
        section = section.replace("bits/and(position, 65535u64)", "bits/and(position, 131071u64)")
    cap = 131072 if batch == 32768 else 65536
    section = once(section, "level6-indexed-insert(heads<", """// Zero heads are always outside the window of a biased position.
// Position zero is seeded separately. Each filled batch lies entirely
// within one revolution of the ring, so writes use consecutive slots.
level6-indexed-insert(heads<""")
    section = once(section, "level6-reference-bucket(key, position)", "lz-hash(key, 16u64)")
    section = once(section, "  ordinal := bits/wrapping-add(position, 1u64)",
                   "  ordinal := bits/wrapping-add(position, 32768u64)")
    section = once(section, "previous != 0u64 && distance < 32768u64", "distance < 32768u64")
    if conditional_seed:
        seed = "  out := [((i == 0u64)? | true => 32768u32 | false => 0u32) | i <- 0u64..=65535u64]."
    else:
        seed = """  out := [0u32 | i <- 0u64..=65535u64].

level6-indexed-seeded-heads() => (out<[u32]:1,65536>) :=
  ~seeded := level6-indexed-empty-heads()
  seeded[1u64] = 32768u32
  out := seeded."""
        section = once(section, "  heads := level6-indexed-empty-heads()", "  heads := level6-indexed-seeded-heads()")
    section = once(section, "  out := [0u32 | i <- 0u64..=65535u64].", seed)
    section = once(section, "0u64, 0u64, heads, links, 0u64, 0u64, tokens, fixed", "0u64, 0u64, heads, links, 1u64, 0u64, tokens, fixed")
    section = once(section, f"  stop := bt-minimum(end, bits/wrapping-add(filled, {batch}u64))",
                   f"""  amount := (filled == 1u64? | true => {batch-1}u64 | false => {batch}u64)
  stop := bt-minimum(end, bits/wrapping-add(filled, amount))
  slot := bits/and(filled, {cap-1}u64)""")
    section = once(section, "level6-indexed-build(heads, links, input, filled, stop)", "level6-indexed-build(heads, links, input, filled, stop, slot)")
    section = once(section, "position<u64>, key<u32>) => (out<level6-indexed-links>)", "position<u64>, slot<u64>, key<u32>) => (out<level6-indexed-links>)")
    section = once(section, f"  written[bits/wrapping-add(bits/and(position, {cap-1}u64), 1u64)]", "  written[bits/wrapping-add(slot, 1u64)]")
    section = once(section, "position<u64>, word<u64>) => (out<level6-indexed-links>)", "position<u64>, slot<u64>, word<u64>) => (out<level6-indexed-links>)")
    section = once(section, "level6-indexed-insert(heads, links, position, bt-narrow32(word))", "level6-indexed-insert(heads, links, position, slot, bt-narrow32(word))")
    for offset in (1, 2, 3):
        section = once(section, f"bits/wrapping-add(position, {offset}u64), bt-narrow32(bits/shift-right-wrap(word,",
                       f"bits/wrapping-add(position, {offset}u64), bits/wrapping-add(slot, {offset}u64), bt-narrow32(bits/shift-right-wrap(word,")
    section = once(section, "position<u64>, stop<u64>) => (out<level6-indexed-links>)", "position<u64>, stop<u64>, slot<u64>) => (out<level6-indexed-links>)")
    section = once(section, "position, word-readable(input, position)", "position, slot, word-readable(input, position)")
    section = once(section, "level6-indexed-insert(heads, links, position, prefix-readable(input, position))",
                   "level6-indexed-insert(heads, links, position, slot, prefix-readable(input, position))")
    section = once(section, "position, step), stop)", "position, step), stop, bits/wrapping-add(slot, step))")
    ready = f"  ready := (look? | true => level6-indexed-ready({arguments()}, input, later, input-length) | false => {{{STATE}}})"
    section = once(section, ready,
                   f"  ready := (look && later >= safe? | true => level6-indexed-refill(heads, links, filled, input, input-length) | false => {{{STATE}}})")
    return section


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--batch", type=int, default=16384, choices=(4096, 8192, 16384, 32704, 32768))
    cli.add_argument("--minimum", type=int, default=10000, choices=(10000, 65536))
    cli.add_argument("--tuned", action="store_true")
    cli.add_argument("--conditional-seed", action="store_true")
    args = cli.parse_args()
    if args.batch == 32768 and not args.tuned:
        cli.error("The 32 KiB batch needs the larger ring in tuned mode")
    if args.batch == 32704 and args.tuned:
        cli.error("Consecutive ring writes need a batch size that divides the ring length")
    args.destination.write_text(make_rolling(args.origin.read_text(), args.batch, args.minimum, args.tuned, args.conditional_seed))


if __name__ == "__main__":
    main()
