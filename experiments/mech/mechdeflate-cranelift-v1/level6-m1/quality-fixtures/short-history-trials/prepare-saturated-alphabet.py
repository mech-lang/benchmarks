"""Stop the initial match-floor census when additional symbols cannot lower it."""

from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[1]
source_path, output_path = map(Path, sys.argv[1:])
source = source_path.read_text()
shared = (root.parent / 'compiler/libraries/mechdeflate/mechdeflate.mec').read_text()
rule = shared.split('optimal-choose-minimum(used<u64>)', 1)[1].split('optimal-used-count(', 1)[0]
choices = [int(value) for value in re.findall(r'(\d+)u8', rule)]
assert len(choices) == 80 and choices == sorted(choices, reverse=True)
cutoff = 1 + max(index for index, length in enumerate(choices) if length > 4)

helper = '''// The four-byte parser clamps the initial match floor to four. Once
// the sample reaches the corresponding alphabet size, more distinct
// symbols cannot change that floor.
level6-capped-alphabet(input<[u8]>, position<u64>, end<u64>, zero<u64>, one<u64>, two<u64>, three<u64>, count<u64>) => (out<u64>) :=
  active := (position < end) && (count < LIMITu64)
  symbol := (active? | true => byte-readable(input, position) | false => 0u64)
  lane := bits/shift-right-wrap(symbol, 6u64)
  flag := bits/shift-left-wrap(1u64, bits/and(symbol, 63u64))
  seen := (lane < 2u64? | true => (lane == 0u64? | true => zero | false => one)
    | false => (lane == 2u64? | true => two | false => three))
  next := bits/or(seen, flag)
  distinct := (seen == next? | true => count | false => bits/wrapping-add(count, 1u64))
  zero-next := (lane == 0u64? | true => next | false => zero)
  one-next := (lane == 1u64? | true => next | false => one)
  two-next := (lane == 2u64? | true => next | false => two)
  three-next := (lane == 3u64? | true => next | false => three)
  out := (active?
    | true => level6-capped-alphabet(input, bits/wrapping-add(position, 1u64), end, zero-next, one-next, two-next, three-next, distinct)
    | false => count).

level6-initial-match-floor(input<[u8]>, position<u64>, count<u64>) => (out<u64>) :=
  end := position + bt-minimum(count, 4096u64)
  out := (count < 512u64? | true => 4u64 | false =>
    level6-four-byte-minimum(optimal-choose-minimum(level6-capped-alphabet(input, position, end, 0u64, 0u64, 0u64, 0u64, 0u64)))).

'''.replace('LIMIT', str(cutoff))
key = 'level6-reference-blocks(input<[u8]>'
assert source.count(key) == 1
source = source.replace(key, helper + key)
old = '  minimum := level6-four-byte-minimum(optimal-minimum-match(input, begin, stop - begin))'
assert source.count(old) == 1
source = source.replace(old, '  minimum := level6-initial-match-floor(input, begin, stop - begin)')
source = source.replace('level6-four-byte-minimum(optimal-minimum-match(input, 0u64, length))', 'level6-initial-match-floor(input, 0u64, length)')
output_path.write_text(source)
