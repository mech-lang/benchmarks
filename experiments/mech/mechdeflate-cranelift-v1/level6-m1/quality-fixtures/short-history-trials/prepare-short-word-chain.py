"""Find short matches from one word comparison per eligible predecessor."""

from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = (root / 'level6-reference-shared-short-buckets.mec').read_text()
marker = 'level6-small-probe-position('
assert source.count(marker) == 2  # definition and one caller
place = source.index(marker)
helper = '''// Before the best match reaches eight bytes, one full prefix load
// gives its exact replacement or establishes the first eight equal bytes.
level6-small-word-chain(history<[u32]:1,6144>, input<[u8]>, position<u64>, bucket<u64>, word<u64>, node<u64>, attempts<u64>, best<u64>, distance<u64>, maximum<u64>, nice<u64>) => (out<level6-match>) :=
  entry<u64> := history[bits/wrapping-add(node, 4096u64)]
  next := bits/and(entry, 65535u64)
  eligible := bits/shift-right-wrap(entry, 16u64) == bucket
  prior := bits/wrapping-sub(node, 1u64)
  difference := (eligible? | true => bits/xor(word, word-readable(input, prior)) | false => 1u64)
  prefix := bits/shift-right-wrap(bits/trailing-zeros(difference), 3u64)
  extended := (prefix == 8u64? | true => extend-length(input, position, prior, 8u64, maximum) | false => prefix)
  better := (extended > best) && (extended >= 4u64)
  found := (better? | true => extended | false => best)
  offset := (better? | true => position - prior | false => distance)
  remaining := (eligible? | true => attempts - 1u64 | false => attempts)
  walk := (remaining != 0u64) && (next != 0u64) && (next < node) && (found < nice)
  out := (walk?
    | true => (found < 8u64?
      | true => level6-small-word-chain(history, input, position, bucket, word, next, remaining, found, offset, maximum, nice)
      | false => level6-small-chain(history, input, position, bucket, bt-narrow32(word), next, remaining, found, offset, maximum, nice))
    | false => {length: found, distance: offset}).

'''
source = source[:place] + helper + source[place:]
a = source.index('level6-small-probe-position(')
b = source.index('level6-small-probe-ready(', a)
part = source[a:b]
part = part.replace('  key := prefix-readable(input, position)', '''  wide := maximum >= 8u64
  word := (wide? | true => word-readable(input, position) | false => bt-word32(prefix-readable(input, position)))
  key := bt-narrow32(word)''')
part = part.replace('  match := level6-small-chain(history, input, position, bucket, key, bt-word32(prior), attempts, floor, 0u64, maximum, bt-minimum(maximum, 65u64))', '''  node := bt-word32(prior)
  nice := bt-minimum(maximum, 65u64)
  direct := wide && (node != 0u64) && (floor < 8u64) && (attempts != 0u64)
  match := (direct?
    | true => level6-small-word-chain(history, input, position, bucket, word, node, attempts, floor, 0u64, maximum, nice)
    | false => level6-small-chain(history, input, position, bucket, key, node, attempts, floor, 0u64, maximum, nice))''')
(root / 'level6-reference-short-word-chain.mec').write_text(source[:a] + part + source[b:])
