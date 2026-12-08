"""Write a one-byte literal gap and the following DEFLATE code together."""


ACCUMULATE = """// One literal uses at most 15 bits. A match uses at most 48.
level6-append-after-literals(bytes<[u8]>, bitbuf<u64>, bitcount<u64>, input<[u8]>, position<u64>, end<u64>, words<[u32]>, code<u64>, width<u64>) => (out<path-written>) :=
  out := ((position < end)?
    | true => level6-append-with-literals(bytes, bitbuf, bitcount, input, position, end, words, code, width)
    | false => level6-accumulate(bytes, bitbuf, bitcount, code, width)).

level6-append-with-literals(bytes<[u8]>, bitbuf<u64>, bitcount<u64>, input<[u8]>, position<u64>, end<u64>, words<[u32]>, code<u64>, width<u64>) => (out<path-written>) :=
  one := bits/wrapping-sub(end, position) == 1u64
  out := (one?
    | true => level6-append-one-literal(bytes, bitbuf, bitcount, input, position, words, code, width)
    | false => level6-append-literal-run(bytes, bitbuf, bitcount, input, position, end, words, code, width)).

level6-append-one-literal(bytes<[u8]>, bitbuf<u64>, bitcount<u64>, input<[u8]>, position<u64>, words<[u32]>, code<u64>, width<u64>) => (out<path-written>) :=
  (literal, used) := level6-symbol-bits(byte-readable(input, position), words)
  combined := bits/or(literal, bits/shift-left-wrap(code, used))
  out := level6-accumulate(bytes, bitbuf, bitcount, combined, bits/wrapping-add(used, width)).

level6-append-literal-run(bytes<[u8]>, bitbuf<u64>, bitcount<u64>, input<[u8]>, position<u64>, end<u64>, words<[u32]>, code<u64>, width<u64>) => (out<path-written>) :=
  literals := level6-write-literal-run(bytes, bitbuf, bitcount, input, position, end, words)
  out := level6-accumulate(literals.bytes, literals.bitbuf, literals.bitcount, code, width).

"""

OLD_LITERAL = """  literals := ((position < match-position)?
    | true => level6-write-literal-run(bytes, bitbuf, bitcount, input, position, match-position, words)
    | false => {bytes: bytes, bitbuf: bitbuf, bitcount: bitcount})
"""


def transform(source):
    for start_name, end_name in (
        ("\nlevel6-write-tokens(", "\n// The codebooks supply"),
        ("\nlevel6-write-coded-tokens(", "\nlevel6-write-compressed("),
    ):
        start = source.index(start_name)
        stop = source.index(end_name, start)
        writer = source[start:stop]
        assert writer.count(OLD_LITERAL) == 1
        writer = writer.replace(OLD_LITERAL, "")
        old = "  step := level6-accumulate(literals.bytes, literals.bitbuf, literals.bitcount, code, width)"
        assert writer.count(old) == 1
        writer = writer.replace(old,
            "  step := level6-append-after-literals(bytes, bitbuf, bitcount, input, position, match-position, words, code, width)")
        source = source[:start] + writer + source[stop:]
    marker = "// Emit the end-of-block symbol with the same writer as literals."
    assert source.count(marker) == 1
    return source.replace(marker, ACCUMULATE + marker)
