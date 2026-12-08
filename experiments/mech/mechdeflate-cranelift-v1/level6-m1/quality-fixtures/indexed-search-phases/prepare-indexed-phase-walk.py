"""Simplify the checked search and construction of indexed predecessors."""

from argparse import ArgumentParser
from pathlib import Path


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def raw_distance(section):
    section = once(section, "  out := (next < 32768u64? | true => next | false => 0u64).",
                   "  out := next.")
    section = once(section, "  visit := distance != 0u64 && best < nice", "  visit := best < nice")
    for name in ("prefix", "suffix"):
        begin = section.index(f"level6-indexed-{name}(links<")
        end = section.index("\n\n", begin)
        loop = section[begin:end]
        loop = once(loop, """      | true => (level6-indexed-next(links, prior, distance)?
        | 0u64 => 0u64
        | next => """, """      | true => (level6-indexed-next(links, prior, distance)?
        | next => (next < 32768u64?
          | true => """)
        loop = once(loop, "bits/wrapping-sub(attempts, 1u64)))", """bits/wrapping-sub(attempts, 1u64))
          | false => 0u64))""")
        section = section[:begin] + loop + section[end:]
    section = once(section, "level6-indexed-next(links, prior, selected) | false => 0u64)",
                   "level6-indexed-next(links, prior, selected) | false => 32768u64)")
    return once(section, "  out := (next != 0u64?\n    | true => level6-indexed-search",
                "  out := (next < 32768u64?\n    | true => level6-indexed-search")


def ending_lower_bound(section):
    begin = section.index("level6-indexed-suffix(links<")
    end = section.index("level6-indexed-search(links<", begin)
    loop = section[begin:end]
    loop = once(loop, "tail-key<u32>, distance<u64>", "tail-key<u32>, nearest<u64>, distance<u64>")
    loop = once(loop, "  out := (level6-indexed-suffix-equals(input, prior, key, tail, tail-key)?",
                """  matched := (distance >= nearest?
    | true => level6-indexed-suffix-equals(input, prior, key, tail, tail-key)
    | false => false)
  out := (matched?""")
    loop = once(loop, "key, tail, tail-key, next,", "key, tail, tail-key, nearest, next,")
    loop = once(loop, "prefix-readable(input, at), distance, attempts)",
                "prefix-readable(input, at), older, distance, attempts)")
    loop = once(loop, "// ending offset as its candidate start lies relative to the probe.",
                """// ending offset as its candidate start lies relative to the probe.
// Predecessors nearer than the latest ending entry cannot match it.
// They still consume the same attempts as ordinary mismatches.""")
    return section[:begin] + loop + section[end:]


def grouped_stores(section):
    begin = section.index("level6-indexed-four(heads<")
    end = section.index("level6-indexed-build(heads<", begin)
    body = ["""// Updating heads in order preserves collision chains. Write the four
// consecutive distances after all four heads have been updated.
level6-indexed-four(heads<[u32]:1,65536>, links<[u16]:1,_>, position<u64>, word<u64>) => (out<level6-indexed-links>) :=
  ~next := heads
  ~written := links
  ordinal := bits/wrapping-add(position, 32768u64)
  base := bits/wrapping-add(position, 1u64)"""]
    for lane in range(4):
        key = "word" if lane == 0 else f"bits/shift-right-wrap(word, {8 * lane}u64)"
        ordinal = "ordinal" if lane == 0 else f"bits/wrapping-add(ordinal, {lane}u64)"
        body += [f"  head-{lane} := bits/wrapping-add(level6-medium-hash({key}), 1u64)",
                 f"  now-{lane} := {ordinal}",
                 f"  distance-{lane} := bits/wrapping-sub(now-{lane}, bt-word32(next[head-{lane}]))",
                 f"  next[head-{lane}] = bt-narrow32(now-{lane})"]
    for lane in range(4):
        slot = "base" if lane == 0 else f"bits/wrapping-add(base, {lane}u64)"
        body.append(f"  written[{slot}] = bt-narrow16(bt-minimum(distance-{lane}, 32768u64))")
    body += ["  out := {heads: next, links: written}.", "", ""]
    return section[:begin] + "\n".join(body) + section[end:]


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("mode", choices=("raw", "ending", "stores"))
    args = cli.parse_args()
    source = args.origin.read_text()
    begin = source.index("level6-indexed-insert(heads<")
    end = source.index("level6-indexed-compress(input<", begin)
    section = source[begin:end]
    transforms = {"raw": raw_distance, "ending": ending_lower_bound, "stores": grouped_stores}
    transformed = transforms[args.mode](section)
    args.destination.write_text(source[:begin] + transformed + source[end:])


if __name__ == "__main__":
    main()
