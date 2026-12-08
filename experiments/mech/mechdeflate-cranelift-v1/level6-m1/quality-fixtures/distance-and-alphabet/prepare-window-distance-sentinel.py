"""Give absent predecessors the excluded DEFLATE window distance."""

from argparse import ArgumentParser
from pathlib import Path


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--raw-distance", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index("// A distance occupies one halfword.")
    stop = source.index("level6-reference-compress-mixed(input<", start)
    indexed = source[start:stop]
    indexed = once(indexed, """// A distance occupies one halfword. A zero link has no previous key
// within the DEFLATE window. The positions are bounded during dispatch.""",
        """// A distance occupies one halfword. The excluded distance 32,768
// represents an absent predecessor, so adding it to a live distance
// always falls outside the usable window.""")
    indexed = once(indexed, "  kept := (distance < 32768u64? | true => distance | false => 0u64)",
                   "  kept := (distance < 32768u64? | true => distance | false => 32768u64)")
    indexed = once(indexed, "  out := (older != 0u64?", "  out := (older < 32768u64?")
    indexed = once(indexed, """  distance := (maximum >= 5u64? | true => level6-indexed-current(links, position) | false => 0u64)
  out := (distance != 0u64?""",
        """  distance := (maximum >= 5u64? | true => level6-indexed-current(links, position) | false => 32768u64)
  out := (distance < 32768u64?""")
    indexed = once(indexed, "  empty := [0u16 | i <- 0u64..=stop, i < stop]",
                   """  ~empty := [0u16 | i <- 0u64..=stop, i < stop]
  empty[1u64] = 32768u16""")
    old_next = "  out := (step != 0u64 && next < 32768u64? | true => next | false => 0u64)."
    if not args.raw_distance:
        indexed = once(indexed, old_next, "  out := (next < 32768u64? | true => next | false => 0u64).")
    else:
        indexed = once(indexed, old_next, "  out := next.")
        for name in ("prefix", "suffix"):
            start_scan = indexed.index(f"level6-indexed-{name}(links<")
            stop_scan = indexed.index("\n\n", start_scan)
            old = indexed[start_scan:stop_scan]
            nested = old.index("    | false => (attempts > 1u64?")
            recurse = old.index(f"level6-indexed-{name}(links,", nested)
            call = old[recurse:].split("))\n", 1)[0] + ")"
            assert call.endswith("bits/wrapping-sub(attempts, 1u64))")
            new = old[:nested] + f"""    | false => (attempts > 1u64?
      | true => (level6-indexed-next(links, prior, distance)?
        | next => (bits/and(next, 32768u64) == 0u64?
          | true => {call}
          | false => 0u64))
      | false => 0u64))."""
            indexed = indexed[:start_scan] + new + indexed[stop_scan:]
        indexed = once(indexed, "  visit := distance != 0u64 && best < nice", "  visit := best < nice")
        indexed = once(indexed, "level6-indexed-next(links, prior, selected) | false => 0u64)",
                       "level6-indexed-next(links, prior, selected) | false => 32768u64)")
        indexed = once(indexed, """  out := (next != 0u64?
    | true => level6-indexed-search""", """  out := (bits/and(next, 32768u64) == 0u64?
    | true => level6-indexed-search""")
    args.destination.write_text(source[:start] + indexed + source[stop:])


if __name__ == "__main__":
    main()
