"""Cache the bytes after the hash key in the indexed predecessor row."""

from argparse import ArgumentParser
from pathlib import Path
import runpy


SCAN = """level6-indexed-prefix(links<@ROW@>, input<[u8]>, position<u64>, key<u32>, entry<u64>, attempts<u64>) => (out<u64>) :=
  distance := level6-indexed-distance(entry)
  prior := bits/wrapping-sub(position, distance)
  out := (prefix-readable(input, prior) == key?
    | true => level6-reference-found(distance, attempts)
    | false => (attempts > 1u64?
      | true => (level6-indexed-next(links, prior, distance, false)?
        | next => (level6-indexed-present(next)?
          | true => level6-indexed-prefix(links, input, position, key, next, bits/wrapping-sub(attempts, 1u64))
          | false => 0u64))
      | false => 0u64)).

// Every match that improves the floor agrees on the cached bytes.
// The probe also verifies their four-byte prefix and any ending not
// covered by the cached bytes. This never changes the visit budget.
level6-indexed-suffix(links<@ROW@>, input<[u8]>, position<u64>, key<u32>, tail<u64>, tail-key<u32>, required<u64>, mask<u64>, entry<u64>, attempts<u64>) => (out<u64>) :=
  distance := level6-indexed-distance(entry)
  prior := bits/wrapping-sub(position, distance)
  cached := bits/and(bits/shift-right-wrap(entry, 16u64), mask) == required
  ending := (cached?
    | true => (tail <= @WIDTH@u64? | true => true | false => prefix-readable(input, bits/wrapping-add(prior, tail)) == tail-key)
    | false => false)
  matched := (ending? | true => prefix-readable(input, prior) == key | false => false)
  out := (matched?
    | true => level6-reference-found(distance, attempts)
    | false => (attempts > 1u64?
      | true => (level6-indexed-next(links, prior, distance, false)?
        | next => (level6-indexed-present(next)?
          | true => level6-indexed-suffix(links, input, position, key, tail, tail-key, required, mask, next, bits/wrapping-sub(attempts, 1u64))
          | false => 0u64))
      | false => 0u64)).

level6-indexed-suffix-start(links<@ROW@>, input<[u8]>, position<u64>, key<u32>, tail<u64>, at<u64>, entry<u64>, attempts<u64>) => (out<u64>) :=
  width := bt-minimum(tail, @WIDTH@u64)
  mask := bits/wrapping-sub(bits/shift-left-wrap(1u64, bits/shift-left-wrap(width, 3u64)), 1u64)
  required := bits/and(level6-indexed-following(input, bits/wrapping-add(position, 4u64)), mask)
  tail-key := (tail <= @WIDTH@u64? | true => 0u32 | false => prefix-readable(input, at))
  out := level6-indexed-suffix(links, input, position, key, tail, tail-key, required, mask, entry, attempts).

level6-indexed-ending(links<@ROW@>, input<[u8]>, position<u64>, key<u32>, tail<u64>, entry<u64>, attempts<u64>) => (out<u64>) :=
  at := bits/wrapping-add(position, tail)
  older := level6-indexed-initial(links, at)
  out := (level6-indexed-present(older)?
    | true => level6-indexed-suffix-start(links, input, position, key, tail, at, entry, attempts)
    | false => 0u64).

"""


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def source_index(original, helpers, width):
    index = helpers["tagged_index"](original, False)
    index = once(index, "position<u64>, key<u32>)", "position<u64>, suffix<u64>)")
    index = once(index, "  bucket := bits/wrapping-add(lz-hash(key, 16u64), 1u64)",
                 "  bucket := bits/wrapping-add(level6-medium-hash(suffix), 1u64)")
    # The low four bytes are the existing key, and the next two or four
    # supply the filter carried by a link to this position.
    index = once(index, "  leading := bits/and(bt-word32(key), 65535u64)",
                 f"  following := bits/and(bits/shift-right-wrap(suffix, 32u64), {(1 << (8 * width)) - 1}u64)")
    index = once(index, "bits/shift-left-wrap(leading, 21u64)", "bits/shift-left-wrap(following, 21u64)")
    index = index.replace("previous-key", "previous-suffix")
    if width == 4:
        index = once(index, "bt-narrow32(bits/or(gap, bits/shift-left-wrap(previous-suffix, 16u64)))",
                     "bits/or(gap, bits/shift-left-wrap(previous-suffix, 16u64))")
    index = once(index, "bits/shift-left-wrap(bits/and(bt-word32(key), 65535u64), 21u64)",
                 "bits/shift-left-wrap(level6-indexed-following(input, 4u64), 21u64)")

    first = index.index("level6-indexed-four(heads<")
    last = index.index("level6-indexed-build(heads<", first)
    group = ["""level6-indexed-four(heads<[u64]:1,65536>, links<[u16]:1,_>, position<u64>, word<u64>, extra<u64>) => (out<level6-indexed-links>) :=
  a := level6-indexed-insert(heads, links, position, word)"""]
    for lane, name, prior in ((1, "b", "a"), (2, "c", "b"), (3, "out", "c")):
        packed = f"bits/shift-right-wrap(word, {8 * lane}u64)"
        if width == 4 or lane == 3:
            packed = f"bits/or({packed}, bits/shift-left-wrap(extra, {64 - 8 * lane}u64))"
        group.append(f"  {name} := level6-indexed-insert({prior}.heads, {prior}.links, bits/wrapping-add(position, {lane}u64), {packed})")
    group[-1] += ".\n\n"
    index = index[:first] + "\n".join(group) + index[last:]
    index = once(index, "large := more && stop - position >= 5u64", f"large := more && stop - position >= {4 + width}u64")
    extra = ("byte-readable(input, bits/wrapping-add(position, 8u64))" if width == 2 else
             "bits/shift-right-wrap(bt-word32(prefix-readable(input, bits/wrapping-add(position, 7u64))), 8u64)")
    index = once(index, "level6-indexed-four(heads, links, position, word-readable(input, position))",
                 f"level6-indexed-four(heads, links, position, word-readable(input, position), {extra})")
    index = once(index, "level6-indexed-insert(heads, links, position, prefix-readable(input, position))",
                 "level6-indexed-insert-tail(heads, links, input, position)")
    following = ("bits/or(byte(input, at), bits/shift-left-wrap(byte(input, bits/wrapping-add(at, 1u64)), 8u64))" if width == 2 else
                 "bt-word32(load-prefix(input, at))")
    # When a full four-byte group is unavailable, a future probe can require
    # at most the bytes before the end. The earlier candidate always has
    # those bytes. Fill the few absent high lanes individually for that tail.
    if width == 4:
        following = """(sequence/length(input) - at >= 4u64?
    | true => bt-word32(prefix-readable(input, at))
    | false => bits/or(bits/or(byte(input, at), bits/shift-left-wrap(byte(input, bits/wrapping-add(at, 1u64)), 8u64)), bits/shift-left-wrap(byte(input, bits/wrapping-add(at, 2u64)), 16u64)))"""
    return f"""level6-indexed-following(input<[u8]>, at<u64>) => (out<u64>) :=
  out := {following}.

level6-indexed-insert-tail(heads<[u64]:1,65536>, links<[u16]:1,_>, input<[u8]>, position<u64>) => (out<level6-indexed-links>) :=
  suffix := level6-indexed-following(input, bits/wrapping-add(position, 4u64))
  key := bt-word32(prefix-readable(input, position))
  out := level6-indexed-insert(heads, links, position, bits/or(key, bits/shift-left-wrap(suffix, 32u64))).

""" + index


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("width", type=int, choices=(2, 4))
    args = cli.parse_args()
    width = args.width
    helpers = runpy.run_path(str(Path(__file__).with_name("prepare-indexed-tagged-keys.py")))
    source = args.origin.read_text()
    start = source.index("// A distance occupies one halfword.")
    index = source.index("<level6-indexed-links> :=", start)
    walk = source.index("level6-indexed-current(links<", index)
    search = source.index("<level6-indexed-match> :=", walk)
    rest = source.index("<level6-indexed-step> :=", search)
    end = source.index("level6-reference-compress-mixed(input<", rest)
    section = source_index(source[index:walk], helpers, width)
    access = helpers["PREFIX"]
    access = access[access.index("level6-indexed-initial("):]
    access = once(access, "bits/and(entry, 4294901760u64)", f"bits/and(entry, {((1 << (8 * width)) - 1) << 16}u64)")
    common = helpers["HELPERS"]
    common = common[common.index("level6-indexed-current("):common.index("@INDEX_ACCESS@")]
    section += (common + access + SCAN).replace("@ROW@", "[u16]:1,_").replace("@WIDTH@", str(width))
    section += helpers["tagged_search"](source[search:rest]) + source[rest:end]
    section = once(section, "position<u64>, key<u64>, entry<u64>, attempts<u64>, best<u64>",
                   "position<u64>, key<u32>, entry<u64>, attempts<u64>, best<u64>")
    section = once(section, "level6-indexed-leading(input, position), entry,", "prefix-readable(input, position), entry,")
    section = once(section, "level6-indexed-seeded-heads(), empty", "level6-indexed-seeded-heads(input), empty")
    packed = "u32" if width == 2 else "u64"
    section = section.replace("[u16]:1,_", f"[{packed}]:1,_")
    section = section.replace("links<[u32]:1,_>", f"links<[{packed}]:1,_>")
    section = once(section, """  ~empty := [0u16 | i <- 0u64..=stop, i < stop]
  empty[1u64] = 32768u16""", f"""  ~empty := [0{packed} | i <- 0u64..=stop, i < stop]
  empty[1u64] = 32768{packed}""")
    args.destination.write_text(source[:start] + "// Cache bytes following each predecessor's hash key.\n" + section + source[end:])


if __name__ == "__main__":
    main()
