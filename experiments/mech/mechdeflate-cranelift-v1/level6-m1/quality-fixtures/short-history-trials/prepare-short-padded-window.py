"""Give the short parser a fixed byte window with readable word tails."""

from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = (root / 'level6-reference-shared-short-buckets.mec').read_text()
a = source.index('<level6-small-probe>')
b = source.index('level6-reference-compress-mixed(', a)
short = source[a:b]
parser, finish = short.split('level6-reference-exact-small(', 1)
parser = parser.replace('input<[u8]>', 'input<[u8]:1,2055>')
parser = parser.replace('prefix-readable(input,', 'level6-short-prefix(input,')
parser = parser.replace('extend-length(input, position, prior, start, maximum)', 'level6-short-extend(input, position, prior, start, maximum)')
finish = finish.replace('  history := level6-zero-small-history()', '  padded := level6-short-window(input)\n  history := level6-zero-small-history()')
finish = finish.replace('level6-small-collect(input,', 'level6-small-collect(padded,')
helper = '''// The short route admits at most 2,048 source bytes. Padding makes
// eight-byte reads valid at every source position. The match length is
// still limited by the original input length.
level6-short-window(input<[u8]>) => (out<[u8]:1,2055>) :=
  out := [huff-byte(byte(input, index)) | index <- 0u64..=2054u64].

level6-short-prefix(input<[u8]:1,2055>, position<u64>) => (out<u32>) :=
  start := bits/and(position, 2047u64)
  out := prefix-readable(input, start).

level6-short-word(input<[u8]:1,2055>, position<u64>) => (out<u64>) :=
  start := bits/and(position, 2047u64)
  out := word-readable(input, start).

level6-short-extend(input<[u8]:1,2055>, position<u64>, previous<u64>, length<u64>, maximum<u64>) => (out<u64>) :=
  left := level6-short-word(input, bits/wrapping-add(position, length))
  right := level6-short-word(input, bits/wrapping-add(previous, length))
  diff := bits/xor(left, right)
  equal := bits/shift-right-wrap(bits/trailing-zeros(diff), 3u64)
  next := bt-minimum(maximum, bits/wrapping-add(length, equal))
  out := ((equal == 8u64 && next < maximum)?
    | true => level6-short-extend(input, position, previous, next, maximum)
    | false => next).

'''
trial = source[:a] + helper + parser + 'level6-reference-exact-small(' + finish + source[b:]
(root / 'level6-reference-short-padded-window.mec').write_text(trial)
