"""Store absolute predecessor positions and test the window at each visit."""

from argparse import ArgumentParser
from pathlib import Path
import runpy


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def absolute_index(index):
    index = once(index, """// A distance occupies one halfword. The excluded distance 32,768
// represents an absent predecessor, so adding it to a live distance
// always falls outside the usable window.""",
                 """// Each entry is the one-based position of its predecessor. The
// zero entry and every expired predecessor fail the same cutoff.
// The bounded index route fits all input positions in a U32.""")
    index = once(index, """  ordinal := bits/wrapping-add(position, 32768u64)
  previous := bt-word32(heads[bucket])
  distance := bits/wrapping-sub(ordinal, previous)
  kept := (distance < 32768u64? | true => distance | false => 32768u64)""",
                 """  ordinal := bits/wrapping-add(position, 1u64)
  previous := heads[bucket]""")
    index = once(index, "= bt-narrow16(kept)", "= previous")
    return once(index, "seeded[1u64] = 32768u32", "seeded[1u64] = 1u32")


def absolute_search():
    helpers = runpy.run_path(str(Path(__file__).with_name("prepare-window-absolute-cursors.py")))
    search = helpers["SEARCH"].replace("@CUTOFF@", "bt-saturating-sub(ordinal, 32768u64)")
    search = search.replace("(out<level6-match>)", "(out<level6-indexed-match>)")
    search = once(search, "  visit := node != 0u64 && best < nice", "  visit := best < nice")
    search = search.replace("level6-indexed-previous(links, node, cutoff)", "level6-indexed-previous(links, node)")
    search = search.replace("(next != 0u64?", "(next > cutoff?")
    search = once(search, "level6-indexed-previous(links, candidate, cutoff)", "level6-indexed-previous(links, candidate)")
    search = once(search, """  older := links[bits/wrapping-add(at, 1u64)]
  out := (older != 0u16?""", """  ordinal := bits/wrapping-add(at, 1u64)
  older := level6-indexed-previous(links, ordinal)
  out := (older > bt-saturating-sub(ordinal, 32768u64)?""")
    search = once(search, "level6-indexed-previous(links, ordinal, cutoff)", "level6-indexed-previous(links, ordinal)")
    search = once(search, "  out := (node != 0u64?", "  out := (node > cutoff?")
    search = once(search, "{length: result, distance: distance}", "{links: links, input: input, length: result, distance: distance}")
    search = once(search, "{length: floor, distance: 0u64}", "{links: links, input: input, length: floor, distance: 0u64}")
    return """<level6-indexed-match> := <{links<[u16]:1,_> input<[u8]> length<u64> distance<u64>}>

level6-indexed-previous(links<[u16]:1,_>, node<u64>) => (out<u64>) :=
  out<u64> := links[node].

""" + search


def compact_index(section, grouped):
    section = section.replace("u32]:1,65536", "u16]:1,65536")
    section = once(section, "next[bucket] = bt-narrow32(ordinal)", "next[bucket] = bt-narrow16(ordinal)")
    section = once(section, "out := [0u32 | i <- 0u64..=65535u64].", "out := [0u16 | i <- 0u64..=65535u64].")
    section = once(section, "seeded[1u64] = 1u32", "seeded[1u64] = 1u16")
    section = once(section, "empty := [0u32", "empty := [0u16")
    section = once(section, "bits/shift-left-wrap(attempts, 32u64)", "bits/shift-left-wrap(attempts, 16u64)")
    section = once(section, "bits/and(found, 4294967295u64)", "bits/and(found, 65535u64)")
    section = once(section, "bits/shift-right-wrap(found, 32u64)", "bits/shift-right-wrap(found, 16u64)")
    if not grouped:
        return section

    first = section.index("level6-indexed-four(heads<")
    last = section.index("level6-indexed-build(heads<", first)
    lines = ["""// The four newest heads must be updated in order if their keys collide.
level6-indexed-four(heads<[u16]:1,65536>, links<[u16]:1,_>, position<u64>, word<u64>) => (out<level6-indexed-links>) :=
  base := bits/wrapping-add(position, 1u64)
  ~next := heads
  ~written := links"""]
    for lane in range(4):
        key = "word" if lane == 0 else f"bits/shift-right-wrap(word, {8 * lane}u64)"
        at = "base" if lane == 0 else f"bits/wrapping-add(base, {lane}u64)"
        lines += [f"  head-{lane} := bits/wrapping-add(level6-medium-hash({key}), 1u64)",
                  f"  at-{lane} := {at}",
                  f"  prior-{lane} := next[head-{lane}]",
                  f"  next[head-{lane}] = bt-narrow16(at-{lane})"]
    lines.extend(f"  written[at-{lane}] = prior-{lane}" for lane in range(4))
    lines += ["  out := {heads: next, links: written}.", "", ""]
    return section[:first] + "\n".join(lines) + section[last:]


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--compact", action="store_true")
    cli.add_argument("--grouped", action="store_true")
    args = cli.parse_args()
    if args.grouped and not args.compact:
        cli.error("Grouped stores are tested on the compact absolute index")
    source = args.origin.read_text()
    begin = source.index("// A distance occupies one halfword.")
    search = source.index("level6-indexed-current(links<", begin)
    end_search = source.index("<level6-indexed-step> :=", search)
    end = source.index("level6-reference-compress-mixed(input<", end_search)
    section = absolute_index(source[begin:search]) + absolute_search() + source[end_search:end]
    section = once(section, """  ~empty := [0u16 | i <- 0u64..=stop, i < stop]
  empty[1u64] = 32768u16""", "  empty := [0u32 | i <- 0u64..=stop, i < stop]")
    if args.compact:
        section = compact_index(section, args.grouped)
        section = once(section, "// The bounded index route fits all input positions in a U32.",
                       "// The last indexed position is at most 65,533 on this route.")
        dispatch = once(source[end:], "length <= 1048576u64?", "length <= 65536u64?")
        args.destination.write_text(source[:begin] + section + dispatch)
    else:
        section = section.replace("[u16]:1,_", "[u32]:1,_")
        args.destination.write_text(source[:begin] + section + source[end:])


if __name__ == "__main__":
    main()
