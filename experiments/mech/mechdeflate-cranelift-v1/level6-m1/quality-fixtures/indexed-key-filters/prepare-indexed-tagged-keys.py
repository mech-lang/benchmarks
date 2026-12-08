"""Carry exact prefix information along the original hash chains."""

from argparse import ArgumentParser
from pathlib import Path


HELPERS = """// In a common bucket the low halfword determines the whole key.
// The bucket fixes the high half of the product by an odd constant.
// Fixing the key's low half leaves multiplication by that same odd
// constant on its high half, which is invertible modulo 65,536.
level6-indexed-leading(input<[u8]>, position<u64>) => (out<u64>) :=
  lo := byte-readable(input, position)
  hi := byte-readable(input, bits/wrapping-add(position, 1u64))
  out := bits/or(lo, bits/shift-left-wrap(hi, 8u64)).

level6-indexed-current(links<@ROW@>, position<u64>) => (out<u64>) :=
  out<u64> := links[bits/wrapping-add(position, 1u64)].

level6-indexed-distance(entry<u64>) => (out<u64>) :=
  out := bits/and(entry, 65535u64).

level6-indexed-present(entry<u64>) => (out<bool>) :=
  out := bits/and(entry, 32768u64) == 0u64.

@INDEX_ACCESS@
level6-indexed-prefix(links<@ROW@>, input<[u8]>, position<u64>, key<u64>, entry<u64>, attempts<u64>) => (out<u64>) :=
  distance := level6-indexed-distance(entry)
  prior := bits/wrapping-sub(position, distance)
  equal := level6-indexed-prefix-match(input, prior, key, entry)
  out := (equal?
    | true => level6-reference-found(distance, attempts)
    | false => (attempts > 1u64?
      | true => (level6-indexed-next(links, prior, distance, equal)?
        | next => (level6-indexed-present(next)?
          | true => level6-indexed-prefix(links, input, position, key, next, bits/wrapping-sub(attempts, 1u64))
          | false => 0u64))
      | false => 0u64)).

level6-indexed-suffix(links<@ROW@>, input<[u8]>, position<u64>, key<u64>, tail<u64>, tail-key<u32>, entry<u64>, attempts<u64>) => (out<u64>) :=
  distance := level6-indexed-distance(entry)
  prior := bits/wrapping-sub(position, distance)
  equal := level6-indexed-prefix-match(input, prior, key, entry)
  matched := (equal?
    | true => prefix-readable(input, bits/wrapping-add(prior, tail)) == tail-key
    | false => false)
  out := (matched?
    | true => level6-reference-found(distance, attempts)
    | false => (attempts > 1u64?
      | true => (level6-indexed-next(links, prior, distance, equal)?
        | next => (level6-indexed-present(next)?
          | true => level6-indexed-suffix(links, input, position, key, tail, tail-key, next, bits/wrapping-sub(attempts, 1u64))
          | false => 0u64))
      | false => 0u64)).

level6-indexed-ending(links<@ROW@>, input<[u8]>, position<u64>, key<u64>, tail<u64>, entry<u64>, attempts<u64>) => (out<u64>) :=
  at := bits/wrapping-add(position, tail)
  older := level6-indexed-initial(links, at)
  out := (level6-indexed-present(older)?
    | true => level6-indexed-suffix(links, input, position, key, tail, prefix-readable(input, at), entry, attempts)
    | false => 0u64).

"""

PREFIX = """level6-indexed-prefix-match(input<[u8]>, prior<u64>, key<u64>, entry<u64>) => (out<bool>) :=
  out := bits/shift-right-wrap(entry, 16u64) == key.

level6-indexed-initial(links<[u32]:1,_>, position<u64>) => (out<u64>) :=
  out := level6-indexed-current(links, position).

level6-indexed-next(links<[u32]:1,_>, prior<u64>, distance<u64>, equal<bool>) => (out<u64>) :=
  entry := level6-indexed-current(links, prior)
  next := bits/wrapping-add(level6-indexed-distance(entry), distance)
  out := bits/or(bits/and(entry, 4294901760u64), next).

"""

EDGE = """// An equal edge propagates the current candidate's key relation.
// A changed edge from an equal candidate is a known mismatch. A
// changed edge from a mismatch needs the actual prefix again.
level6-indexed-prefix-match(input<[u8]>, prior<u64>, key<u64>, entry<u64>) => (out<bool>) :=
  state := bits/shift-right-wrap(entry, 16u64)
  out := (state?
    | 0u64 => false
    | 1u64 => true
    | * => level6-indexed-leading(input, prior) == key).

level6-indexed-initial(links<[u16]:1,_>, position<u64>) => (out<u64>) :=
  entry := level6-indexed-current(links, position)
  gap := bits/and(entry, 32767u64)
  state := bits/and(bits/shift-left-wrap(entry, 1u64), 65536u64)
  out := (gap != 0u64? | true => bits/or(gap, state) | false => 32768u64).

level6-indexed-next(links<[u16]:1,_>, prior<u64>, distance<u64>, equal<bool>) => (out<u64>) :=
  entry := level6-indexed-current(links, prior)
  gap := bits/and(entry, 32767u64)
  same := entry >= 32768u64
  state := (same? | true => (equal? | true => 65536u64 | false => 0u64)
                | false => (equal? | true => 0u64 | false => 131072u64))
  next := (gap != 0u64? | true => bits/wrapping-add(distance, gap) | false => 32768u64)
  out := bits/or(next, state).

"""

BUILDER_TAG = """  gap := (distance < 32768u64? | true => distance | false => 32768u64)
  stored := bt-narrow32(bits/or(gap, bits/shift-left-wrap(previous-key, 16u64)))"""
BUILDER_EDGE = """  equal := previous-key == leading
  stored := (distance < 32768u64?
    | true => bt-narrow16(bits/or(distance, (equal? | true => 32768u64 | false => 0u64)))
    | false => 0u16)"""


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def tagged_index(section, edge):
    section = section.replace("heads<[u32]:1,65536>", "heads<[u64]:1,65536>")
    section = section.replace("(out<[u32]:1,65536>)", "(out<[u64]:1,65536>)")
    section = once(section, "  previous := bt-word32(heads[bucket])\n  distance := bits/wrapping-sub(ordinal, previous)\n"
                   "  kept := (distance < 32768u64? | true => distance | false => 32768u64)",
                   """  head := heads[bucket]
  previous := bits/and(head, 2097151u64)
  previous-key := bits/shift-right-wrap(head, 21u64)
  leading := bits/and(bt-word32(key), 65535u64)
  distance := bits/wrapping-sub(ordinal, previous)
""" + (BUILDER_EDGE if edge else BUILDER_TAG))
    section = once(section, "next[bucket] = bt-narrow32(ordinal)",
                   "next[bucket] = bits/or(ordinal, bits/shift-left-wrap(leading, 21u64))")
    section = once(section, "] = bt-narrow16(kept)", "] = stored")
    section = once(section, "  out := [0u32 | i <- 0u64..=65535u64].", "  out := [0u64 | i <- 0u64..=65535u64].")
    section = once(section, "level6-indexed-seeded-heads() =>", "level6-indexed-seeded-heads(input<[u8]>) =>")
    section = once(section, "  seeded[1u64] = 32768u32",
                   """  key := prefix-readable(input, 0u64)
  same-bucket := lz-hash(key, 16u64) == 0u64
  tagged := bits/or(32768u64, bits/shift-left-wrap(bits/and(bt-word32(key), 65535u64), 21u64))
  seeded[1u64] = (same-bucket? | true => tagged | false => 0u64)""")
    return section


def tagged_search(section):
    section = once(section, "position<u64>, key<u32>, distance<u64>, attempts<u64>",
                   "position<u64>, key<u64>, entry<u64>, attempts<u64>")
    section = once(section, "  visit := distance != 0u64 && best < nice", "  visit := best < nice")
    section = once(section, "position, key, tail, distance, attempts)", "position, key, tail, entry, attempts)")
    section = once(section, "position, key, distance, attempts)", "position, key, entry, attempts)")
    section = once(section, "level6-indexed-next(links, prior, selected) | false => 0u64)",
                   "level6-indexed-next(links, prior, selected, true) | false => 32768u64)")
    section = once(section, "  out := (next != 0u64?", "  out := (level6-indexed-present(next)?")
    section = once(section, """  distance := (maximum >= 5u64? | true => level6-indexed-current(links, position) | false => 32768u64)
  out := (distance < 32768u64?
    | true => level6-indexed-search(links, input, position, prefix-readable(input, position), distance,""",
                   """  entry := (maximum >= 5u64? | true => level6-indexed-initial(links, position) | false => 32768u64)
  out := (level6-indexed-present(entry)?
    | true => level6-indexed-search(links, input, position, level6-indexed-leading(input, position), entry,""")
    return section


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("mode", choices=("prefix", "edge"))
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index("// A distance occupies one halfword.")
    index = source.index("<level6-indexed-links> :=", start)
    walk = source.index("level6-indexed-current(links<", index)
    search = source.index("<level6-indexed-match> :=", walk)
    rest = source.index("<level6-indexed-step> :=", search)
    end = source.index("level6-reference-compress-mixed(input<", rest)
    edge = args.mode == "edge"
    section = tagged_index(source[index:walk], edge)
    section += HELPERS.replace("@ROW@", "[u16]:1,_").replace("@INDEX_ACCESS@", EDGE if edge else PREFIX)
    section += tagged_search(source[search:rest]) + source[rest:end]
    section = once(section, "level6-indexed-seeded-heads(), empty", "level6-indexed-seeded-heads(input), empty")
    if edge:
        section = once(section, """  ~empty := [0u16 | i <- 0u64..=stop, i < stop]
  empty[1u64] = 32768u16""", "  empty := [0u16 | i <- 0u64..=stop, i < stop]")
    else:
        section = section.replace("[u16]:1,_", "[u32]:1,_")
        section = once(section, """  ~empty := [0u16 | i <- 0u64..=stop, i < stop]
  empty[1u64] = 32768u16""", """  ~empty := [0u32 | i <- 0u64..=stop, i < stop]
  empty[1u64] = 32768u32""")
    explanation = """// The seed is kept only when its real key belongs to bucket zero.
// A mismatched seed is the last node and cannot affect a selected match.
// A packed head uses 21 bits for the bounded ordinal and 16 for the key.
"""
    args.destination.write_text(source[:start] + explanation + section + source[end:])


if __name__ == "__main__":
    main()
