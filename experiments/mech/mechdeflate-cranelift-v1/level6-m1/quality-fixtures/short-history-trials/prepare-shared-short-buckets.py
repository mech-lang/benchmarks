"""Keep exact bucket order in a small table for inputs of at most 2 KiB."""

from pathlib import Path


root = Path(__file__).resolve().parents[1]
base = (root / 'level6-reference-hoisted-predecessors.mec').read_text()
prior_trial = (root / 'quality-round/short-exact.mec').read_text()
small = '''<level6-small-probe> := <{history<[u32]:1,6144> length<u64> distance<u64>}>
<level6-small-seek> := <{history<[u32]:1,6144> position<u64> length<u64> distance<u64>}>
<level6-small-choice> := <{history<[u32]:1,6144> position<u64> length<u64> distance<u64> looked<bool>}>
<level6-small-candidate> := <{node<u64> remaining<u64> next<u64>}>

// Several full buckets share one head. The stored bucket discriminates
// their interleaved predecessors without spending attempts on other keys.
level6-small-slot(bucket<u64>) => (out<u64>) :=
  out := bits/wrapping-add(bits/and(bucket, 4095u64), 1u64).

level6-small-insert(history<[u32]:1,6144>, position<u64>, bucket<u64>, slot<u64>, previous<u32>) => (out<[u32]:1,6144>) :=
  node := bits/wrapping-add(position, 1u64)
  previous-word<u64> := previous
  cell := bt-narrow32(bits/or(bits/shift-left-wrap(bucket, 16u64), previous-word))
  ~indexed := history
  indexed[slot] = bt-narrow32(node)
  indexed[bits/wrapping-add(node, 4096u64)] = cell
  out := indexed.

level6-small-index-position(history<[u32]:1,6144>, input<[u8]>, position<u64>) => (out<[u32]:1,6144>) :=
  bucket := level6-reference-bucket(prefix-readable(input, position), position)
  slot := level6-small-slot(bucket)
  out := level6-small-insert(history, position, bucket, slot, history[slot]).

level6-small-index-range(history<[u32]:1,6144>, input<[u8]>, position<u64>, stop<u64>) => (out<[u32]:1,6144>) :=
  out := ((position < stop)?
    | true => level6-small-index-range(level6-small-index-position(history, input, position), input, bits/wrapping-add(position, 1u64), stop)
    | false => history).

level6-small-find-candidate(history<[u32]:1,6144>, input<[u8]>, bucket<u64>, key<u32>, tail-at<u64>, tail-key<u32>, node<u64>, attempts<u64>) => (out<level6-small-candidate>) :=
  entry<u64> := history[bits/wrapping-add(node, 4096u64)]
  next := bits/and(entry, 65535u64)
  same-bucket := bits/shift-right-wrap(entry, 16u64) == bucket
  prior := bits/wrapping-sub(node, 1u64)
  ending := (same-bucket? | true => prefix-readable(input, bits/wrapping-add(prior, tail-at)) == tail-key | false => false)
  matched := ((ending && tail-at != 0u64)? | true => prefix-readable(input, prior) == key | false => ending)
  remaining := (same-bucket? | true => attempts - 1u64 | false => attempts)
  out := (matched?
    | true => {node: node, remaining: attempts, next: next}
    | false => ((next != 0u64 && next < node && remaining != 0u64)?
      | true => level6-small-find-candidate(history, input, bucket, key, tail-at, tail-key, next, remaining)
      | false => {node: 0u64, remaining: 0u64, next: 0u64})).

level6-small-chain(history<[u32]:1,6144>, input<[u8]>, position<u64>, bucket<u64>, key<u32>, node<u64>, attempts<u64>, best<u64>, distance<u64>, maximum<u64>, nice<u64>) => (out<level6-match>) :=
  visit := (node != 0u64) && (attempts != 0u64) && (best < nice)
  tail-at := bt-saturating-sub(best, 3u64)
  tail-key := ((visit && tail-at != 0u64)? | true => prefix-readable(input, bits/wrapping-add(position, tail-at)) | false => key)
  candidate := (visit?
    | true => level6-small-find-candidate(history, input, bucket, key, tail-at, tail-key, node, attempts)
    | false => {node: 0u64, remaining: 0u64, next: 0u64})
  prior := bits/wrapping-sub(candidate.node, 1u64)
  start := ((tail-at <= 4u64)? | true => tail-at + 4u64 | false => 4u64)
  length := ((candidate.remaining != 0u64)? | true => extend-length(input, position, prior, start, maximum) | false => best)
  better := length > best
  found := (better? | true => length | false => best)
  chosen := (better? | true => position - prior | false => distance)
  walk := (found < nice) && (candidate.remaining > 1u64) && (candidate.next != 0u64) && (candidate.next < candidate.node)
  out := (walk?
    | true => level6-small-chain(history, input, position, bucket, key, candidate.next, candidate.remaining - 1u64, found, chosen, maximum, nice)
    | false => {length: found, distance: chosen}).

level6-small-probe-position(history<[u32]:1,6144>, input<[u8]>, position<u64>, floor<u64>, attempts<u64>, maximum<u64>) => (out<level6-small-probe>) :=
  key := prefix-readable(input, position)
  bucket := level6-reference-bucket(key, position)
  slot := level6-small-slot(bucket)
  prior := history[slot]
  match := level6-small-chain(history, input, position, bucket, key, bt-word32(prior), attempts, floor, 0u64, maximum, bt-minimum(maximum, 65u64))
  indexed := level6-small-insert(history, position, bucket, slot, prior)
  out := {history: indexed, length: match.length, distance: match.distance}.

'''
small += prior_trial[prior_trial.index('level6-small-probe-ready('):]
small = small.replace('history<[u32]>', 'history<[u32]:1,6144>')
small = small.replace(', slots<u64>', '').replace(', slots,', ',')
start = small.index('  slots := ')
end = small.index('  tokens := ', start)
small = small[:start] + '''  history := level6-zero-small-history()
  minimum := level6-four-byte-minimum(optimal-minimum-match(input, 0u64, length))
''' + small[end:]
small += '''\nlevel6-zero-small-history() => (out<[u32]:1,6144>) :=
  out := [0u32 | i <- 0u64..=6143u64].

'''
marker = 'level6-reference-compress-mixed(input<[u8]>'
assert base.count(marker) == 1
base = base.replace(marker, small + marker)
old = '    | false => level6-reference-compress(input, output)).'
assert base.count(old) == 1
base = base.replace(old, '''    | false => ((length <= 2048u64)?
      | true => level6-reference-exact-small(input, output, length)
      | false => level6-reference-compress(input, output))).''')
(root / 'level6-reference-shared-short-buckets.mec').write_text(base)
