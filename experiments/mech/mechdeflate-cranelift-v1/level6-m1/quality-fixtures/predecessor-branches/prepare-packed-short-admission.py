"""Use packed reads to rule out expensive stored and periodic tests."""

from pathlib import Path
import sys


origin, destination = map(Path, sys.argv[1:3])
mode = sys.argv[3]
assert mode in ('sample', 'period', 'both')
source = origin.read_text()


def replace_once(old, new):
    global source
    assert source.count(old) == 1, old
    source = source.replace(old, new)


if mode in ('sample', 'both'):
    replace_once(
        'level6-uniform-sample(input<[u8]>, position<u64>, count<u64>, minimum<u64>) => (out<bool>) :=',
        '''// A sample drawn entirely from the low half of the byte alphabet
// cannot contain the 208 distinct values required by the large screen.
level6-sample-low-word-group(input<[u8]>, at<u64>) => (out<bool>) :=
  a := word-readable(input, at)
  b := word-readable(input, bits/wrapping-add(at, 8u64))
  c := word-readable(input, bits/wrapping-add(at, 16u64))
  d := word-readable(input, bits/wrapping-add(at, 24u64))
  all := bits/or(bits/or(a, b), bits/or(c, d))
  out := bits/and(all, 9259542123273814144u64) == 0u64.

level6-sample-low-half(input<[u8]>, at<u64>, end<u64>) => (out<bool>) :=
  more := at < end
  low := (more? | true => level6-sample-low-word-group(input, at) | false => true)
  out := ((more && low)?
    | true => level6-sample-low-half(input, bits/wrapping-add(at, 32u64), end)
    | false => low).

level6-uniform-sample(input<[u8]>, position<u64>, count<u64>, minimum<u64>) => (out<bool>) :=
  reject := ((count == 512u64 && minimum > 128u64)?
    | true => level6-sample-low-half(input, position, bits/wrapping-add(position, 512u64))
    | false => false)
  out := (reject?
    | true => false
    | false => level6-uniform-sample-distinct(input, position, count, minimum)).

level6-uniform-sample-distinct(input<[u8]>, position<u64>, count<u64>, minimum<u64>) => (out<bool>) :=''',
    )

if mode in ('period', 'both'):
    start = source.index('level6-find-reference-period(input<[u8]>')
    stop = source.index('level6-period-prefix-hash(', start)
    period = '''level6-find-reference-period(input<[u8]>, first<u64>, length<u64>, candidate<u64>) => (out<u64>) :=
  leading := bits/and(first, 255u64)
  repeated := bits/wrapping-mul(leading, 72340172838076673u64)
  out := level6-find-period-group(input, first, length, candidate, repeated, 0u64).

// Any usable period starts with the input's first byte. Visit flagged
// positions in order and check the entire candidate as before.
level6-find-period-group(input<[u8]>, first<u64>, length<u64>, at<u64>, repeated<u64>, pending<u64>) => (out<u64>) :=
  more := at <= 64u64
  lanes := (more?
    | true => (pending != 0u64?
      | true => pending
      | false => level6-anchor-lanes(bits/xor(word-readable(input, at), repeated), 18446744073709551615u64))
    | false => 0u64)
  offset := bits/shift-right-wrap(bits/trailing-zeros(lanes), 3u64)
  candidate := bits/wrapping-add(at, offset)
  head := ((lanes != 0u64 && candidate <= 64u64)? | true => word-readable(input, candidate) == first | false => false)
  same := (head? | true => extend-length(input, candidate, 0u64, 8u64, length - candidate) == length - candidate | false => false)
  rest := bits/and(lanes, bits/wrapping-sub(lanes, 1u64))
  step := (rest == 0u64? | true => bits/wrapping-add(at, 8u64) | false => at)
  out := (same?
    | true => candidate
    | false => (more?
      | true => level6-find-period-group(input, first, length, step, repeated, rest)
      | false => 0u64)).

'''
    source = source[:start] + period + source[stop:]

destination.write_text(source)
