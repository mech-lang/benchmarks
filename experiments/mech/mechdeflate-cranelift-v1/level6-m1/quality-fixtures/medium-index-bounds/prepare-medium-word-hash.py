"""Compute the same 16 hash bits directly from loaded byte words."""

from argparse import ArgumentParser
from pathlib import Path


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("origin", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--batched", action="store_true")
    args = cli.parse_args()
    source = args.origin.read_text()
    start = source.index("level6-medium-reverse-key(history<")
    stop = source.index("level6-medium-reverse-tail(history<", start)
    index = source[start:stop]
    head = "  bucket := lz-hash(key, 16u64)"
    offset_head = "  bucket := bits/wrapping-add(lz-hash(key, 16u64), 1u64)"
    relocated = head in index
    assert relocated or offset_head in index
    before = "  bucket := level6-medium-hash(key)"
    after = "  bucket := bits/wrapping-add(level6-medium-hash(key), 1u64)"
    key = index[:index.index("level6-medium-reverse-four(history<")]
    word = key.replace("level6-medium-reverse-key(", "level6-medium-reverse-word(", 1)
    word = word.replace("key<u32>", "key<u64>").replace(head if relocated else offset_head, before if relocated else after)
    narrow = """level6-medium-reverse-key(history<[u16]:1,75856>, position<u64>, key<u32>) => (out<[u16]:1,75856>) :=
  out := level6-medium-reverse-word(history, position, bt-word32(key)).

"""
    packed = index[index.index("level6-medium-reverse-four(history<"):]
    if args.batched:
        bucket = ("level6-medium-hash({word})" if relocated else
                  "bits/wrapping-add(level6-medium-hash({word}), 1u64)")
        packed = """level6-medium-reverse-four(history<[u16]:1,75856>, position<u64>, word<u64>) => (out<[u16]:1,75856>) :=
  a := @A@
  b := @B@
  c := @C@
  d := @D@
  fourth := level6-medium-reverse-insert(history, bits/wrapping-add(position, 3u64), d)
  third := level6-medium-reverse-insert(fourth, bits/wrapping-add(position, 2u64), c)
  second := level6-medium-reverse-insert(third, bits/wrapping-add(position, 1u64), b)
  out := level6-medium-reverse-insert(second, position, a).

"""
        keys = ("word", *(f"bits/shift-right-wrap(word, {shift}u64)" for shift in (8, 16, 24)))
        for name, value in zip("ABCD", keys, strict=True):
            packed = packed.replace(f"@{name}@", bucket.format(word=value))
    else:
        packed = packed.replace("level6-medium-reverse-key(", "level6-medium-reverse-word(")
        packed = packed.replace("bt-narrow32(word)", "word")
        for shift in (8, 16, 24):
            wide = f"bits/shift-right-wrap(word, {shift}u64)"
            packed = packed.replace(f"bt-narrow32({wide})", wide)
    # The low 32 bits of the product depend only on the low 32 bits
    # of the key. The shift and mask select the original hash bits.
    hashing = """level6-medium-hash(key<u64>) => (out<u64>) :=
  product := bits/wrapping-mul(key, 506832829u64)
  out := bits/and(bits/shift-right-wrap(product, 16u64), 65535u64).

"""
    args.destination.write_text(source[:start] + hashing + word + narrow + packed + source[stop:])


if __name__ == "__main__":
    main()
