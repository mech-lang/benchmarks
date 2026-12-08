"""Combine short literal tails with the following code when they fit."""

ROUTE = """  gap := bits/wrapping-sub(end, position)
  out := (gap?
    | 1u64 => level6-append-one-literal(bytes, bitbuf, bitcount, input, position, words, code, width)
    | 2u64 => level6-append-short-tail(bytes, bitbuf, bitcount, input, position, 2u64, words, code, width)
    | 3u64 => level6-append-short-tail(bytes, bitbuf, bitcount, input, position, 3u64, words, code, width)
    | * => level6-append-literal-run(bytes, bitbuf, bitcount, input, position, end, words, code, width)).
"""

SHORT_TAIL = """level6-append-short-tail(bytes<[u8]>, bitbuf<u64>, bitcount<u64>, input<[u8]>, position<u64>, count<u64>, words<[u32]>, code<u64>, width<u64>) => (out<path-written>) :=
  (literals, used) := level6-literal-tail(input, position, count, words)
  total := bits/wrapping-add(used, width)
  combined := bits/or(literals, bits/shift-left-wrap(code, used))
  out := (total < 64u64?
    | true => level6-accumulate(bytes, bitbuf, bitcount, combined, total)
    | false => level6-append-wide-tail(bytes, bitbuf, bitcount, literals, used, code, width)).

level6-append-wide-tail(bytes<[u8]>, bitbuf<u64>, bitcount<u64>, literals<u64>, used<u64>, code<u64>, width<u64>) => (out<path-written>) :=
  first := level6-accumulate(bytes, bitbuf, bitcount, literals, used)
  out := level6-accumulate(first.bytes, first.bitbuf, first.bitcount, code, width).

"""


def transform(source):
    start = source.index("  one := bits/wrapping-sub(end, position)", source.index("level6-append-with-literals("))
    stop = source.index("\nlevel6-append-one-literal(", start)
    source = source[:start] + ROUTE + source[stop:]
    at = source.index("level6-append-literal-run(bytes<[u8]>")
    return source[:at] + SHORT_TAIL + source[at:]
