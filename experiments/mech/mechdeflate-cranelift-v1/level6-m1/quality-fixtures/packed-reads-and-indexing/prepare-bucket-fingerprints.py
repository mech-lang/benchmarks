"""Keep the exact prefix and relative predecessor together in each ring cell."""

from pathlib import Path


root = Path(__file__).resolve().parents[1]
source = (root / 'level6-reference-hoisted-predecessors.mec').read_text()
source = source.replace('<[u16]:1,98304>', '<[u32]:1,98304>')
start = source.index('level6-reference-bucket(')
end = source.index('level6-index-reference-range(', start)
source = source[:start] + '''level6-reference-bucket(mixed<u64>, position<u64>) => (out<u64>) :=
  out := (position == 0u64? | true => 0u64 | false => bits/shift-right-wrap(mixed, 16u64)).

level6-zero-history() => (out<[u32]:1,98304>) :=
  out := [0u32 | i <- 0u64..=98303u64].

level6-rebase-cell(cell<u32>) => (out<u32>) :=
  word<u64> := cell
  rebased := (word < 32768u64? | true => 0u64 | false => bits/wrapping-sub(word, 32768u64))
  out := (word >= 2147483648u64? | true => cell | false => bt-narrow32(rebased)).

level6-rebase-history(history<[u32]:1,98304>) => (out<[u32]:1,98304>) :=
  out := level6-rebase-cell(history).

level6-history-window(history<[u32]:1,98304>, position<u64>) => (out<[u32]:1,98304>) :=
  slide := (position != 0u64) && (bits/and(position, 32767u64) == 0u64)
  out := (slide? | true => level6-rebase-history(history) | false => history).

// The multiply permutes U32, so the bucket and low half determine the key.
// The reference forces the first position into bucket zero. If that is
// not its natural bucket, keep an empty cell so it fails every key check.
// Tagged links survive rebasing as their distances are relative.
level6-reference-insert(history<[u32]:1,98304>, position<u64>, bucket<u64>, mixed<u64>, prior<u32>) => (out<[u32]:1,98304>) :=
  slot := bits/and(position, 32767u64)
  node := bits/wrapping-add(32768u64, slot)
  previous<u64> := prior
  delta := bits/wrapping-sub(node, previous)
  link := ((delta < 32768u64)? | true => delta | false => 0u64)
  unnatural := bits/shift-right-wrap(mixed, 16u64) != bucket
  fingerprint := bits/shift-left-wrap(bits/or(bits/and(mixed, 65535u64), 65536u64), 15u64)
  packed := (unnatural? | true => 0u32 | false => bt-narrow32(bits/or(fingerprint, link)))
  ~indexed := history
  indexed[bits/wrapping-add(bucket, 1u64)] = bt-narrow32(node)
  indexed[bits/wrapping-add(slot, 65537u64)] = packed
  out := indexed.

level6-index-reference-position(history<[u32]:1,98304>, input<[u8]>, position<u64>) => (out<[u32]:1,98304>) :=
  current := level6-history-window(history, position)
  mixed := level6-mix-key(prefix-readable(input, position))
  bucket := level6-reference-bucket(mixed, position)
  prior := current[bits/wrapping-add(bucket, 1u64)]
  out := level6-reference-insert(current, position, bucket, mixed, prior).

''' + source[end:]

start = source.index('<level6-chain-candidate> :=')
end = source.index('level6-reference-probe(', start)
source = source[:start] + '''<level6-chain-candidate> := <{node<u64> remaining<u64> next<u64>}>

level6-reference-find-candidate(ring<[u32]:1,98304>, input<[u8]>, tail-base<u64>, cutoff<u64>, fingerprint<u64>, tail-key<u32>, has-tail<bool>, node<u64>, attempts<u64>) => (out<level6-chain-candidate>) :=
  entry<u64> := ring[bits/wrapping-add(bits/and(node, 32767u64), 65537u64)]
  delta := bits/and(entry, 32767u64)
  older := (delta != 0u64) && (delta < bits/wrapping-sub(node, cutoff))
  next := (older? | true => bits/wrapping-sub(node, delta) | false => 0u64)
  same := bits/shift-right-wrap(entry, 15u64) == fingerprint
  matched := (same?
    | true => (has-tail? | true => prefix-readable(input, bits/wrapping-add(tail-base, node)) == tail-key | false => true)
    | false => false)
  out := (matched?
    | true => {node: node, remaining: attempts, next: next}
    | false => ((next != 0u64 && attempts > 1u64)?
      | true => level6-reference-find-candidate(ring, input, tail-base, cutoff, fingerprint, tail-key, has-tail, next, attempts - 1u64)
      | false => {node: 0u64, remaining: 0u64, next: 0u64})).

level6-reference-chain(ring<[u32]:1,98304>, input<[u8]>, position<u64>, current<u64>, fingerprint<u64>, node<u64>, attempts<u64>, best<u64>, distance<u64>, maximum<u64>, nice<u64>) => (out<level6-match>) :=
  cutoff := current - 32768u64
  visit := (node > cutoff) && (attempts != 0u64) && (best < nice)
  tail-at := bt-saturating-sub(best, 3u64)
  tail-base := bits/wrapping-add(bits/wrapping-sub(position, current), tail-at)
  has-tail := tail-at != 0u64
  tail-key := ((visit && has-tail)? | true => prefix-readable(input, bits/wrapping-add(position, tail-at)) | false => 0u32)
  candidate := (visit?
    | true => level6-reference-find-candidate(ring, input, tail-base, cutoff, fingerprint, tail-key, has-tail, node, attempts)
    | false => {node: 0u64, remaining: 0u64, next: 0u64})
  offset := bits/wrapping-sub(current, candidate.node)
  prior := bits/wrapping-sub(position, offset)
  length := ((candidate.remaining != 0u64)? | true => extend-length(input, position, prior, 4u64, maximum) | false => best)
  better := length > best
  found := (better? | true => length | false => best)
  found-distance := (better? | true => offset | false => distance)
  walk := (found < nice) && (candidate.remaining > 1u64) && (candidate.next != 0u64)
  out := (walk?
    | true => level6-reference-chain(ring, input, position, current, fingerprint, candidate.next, candidate.remaining - 1u64, found, found-distance, maximum, nice)
    | false => {length: found, distance: found-distance}).

level6-reference-search(history<[u32]:1,98304>, input<[u8]>, position<u64>, floor<u64>, attempts<u64>, maximum<u64>, nice<u64>) => (out<level6-search-result>) :=
  current := bits/wrapping-add(32768u64, bits/and(position, 32767u64))
  mixed := level6-mix-key(prefix-readable(input, position))
  bucket := level6-reference-bucket(mixed, position)
  head := history[bits/wrapping-add(bucket, 1u64)]
  fingerprint := bits/or(bits/and(mixed, 65535u64), 65536u64)
  match := level6-reference-chain(history, input, position, current, fingerprint, bt-word32(head), attempts, floor, 0u64, maximum, nice)
  indexed := level6-reference-insert(history, position, bucket, mixed, head)
  out := {history: indexed, length: match.length, distance: match.distance}.

''' + source[end:]

(root / 'level6-reference-bucket-fingerprints.mec').write_text(source)
