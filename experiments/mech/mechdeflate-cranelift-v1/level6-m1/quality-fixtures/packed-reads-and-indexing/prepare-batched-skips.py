"""Use one word load for adjacent hash keys inside a skipped match span."""

from pathlib import Path


root = Path(__file__).resolve().parents[1]
source = (root / 'level6-reference-hoisted-predecessors.mec').read_text()
start = source.index('level6-index-reference-position(')
end = source.index('level6-skip-reference(', start)
source = source[:start] + '''level6-index-reference-key(history<[u16]:1,98304>, position<u64>, key<u32>) => (out<[u16]:1,98304>) :=
  bucket := level6-reference-bucket(key, position)
  prior := history[bits/wrapping-add(bucket, 1u64)]
  out := level6-reference-insert(history, position, bucket, prior).

// Each following key overlaps the preceding key by three bytes. Do not
// batch across a history rebase, which changes the position representation.
level6-index-reference-word(history<[u16]:1,98304>, position<u64>, word<u64>) => (out<[u16]:1,98304>) :=
  a := level6-index-reference-key(history, position, bt-narrow32(word))
  b := level6-index-reference-key(a, bits/wrapping-add(position, 1u64), bt-narrow32(bits/shift-right-wrap(word, 8u64)))
  c := level6-index-reference-key(b, bits/wrapping-add(position, 2u64), bt-narrow32(bits/shift-right-wrap(word, 16u64)))
  d := level6-index-reference-key(c, bits/wrapping-add(position, 3u64), bt-narrow32(bits/shift-right-wrap(word, 24u64)))
  out := level6-index-reference-key(d, bits/wrapping-add(position, 4u64), bt-narrow32(bits/shift-right-wrap(word, 32u64))).

level6-index-reference-range(history<[u16]:1,98304>, input<[u8]>, position<u64>, stop<u64>) => (out<[u16]:1,98304>) :=
  more := position < stop
  group := (bt-saturating-sub(stop, position) >= 5u64) && (bits/and(position, 32767u64) <= 32763u64)
  current := (more? | true => level6-history-window(history, position) | false => history)
  indexed := (group?
    | true => level6-index-reference-word(current, position, word-readable(input, position))
    | false => (more?
      | true => level6-index-reference-key(current, position, prefix-readable(input, position))
      | false => current))
  step := (group? | true => 5u64 | false => 1u64)
  out := (more?
    | true => level6-index-reference-range(indexed, input, bits/wrapping-add(position, step), stop)
    | false => indexed).

''' + source[end:]
(root / 'level6-reference-batched-skips.mec').write_text(source)
