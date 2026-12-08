"""Keep the next two nodes together to shorten the serialized link walk."""

from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = (root / 'level6-reference-hoisted-predecessors.mec').read_text()
source = source.replace('[u16]:1,98304', '[u32]:1,98304')
source = source.replace('out := [0u16 | i <- 0u64..=98303u64].', 'out := [0u32 | i <- 0u64..=98303u64].')

a = source.index('level6-rebased-history(')
b = source.index('level6-index-reference-position(', a)
source = source[:a] + '''level6-pair-low(cell<u32>) => (out<u64>) :=
  out := bits/and(bt-word32(cell), 65535u64).

level6-pair-high(cell<u32>) => (out<u64>) :=
  out := bits/shift-right-wrap(bt-word32(cell), 16u64).

level6-pair-rebase(cell<u32>) => (out<u32>) :=
  low := bt-word16(rebase-node(bt-narrow16(level6-pair-low(cell))))
  high := bt-word16(rebase-node(bt-narrow16(level6-pair-high(cell))))
  out := bt-narrow32(bits/or(low, bits/shift-left-wrap(high, 16u64))).

level6-rebased-history(history<[u32]:1,98304>) => (out<[u32]:1,98304>) :=
  out := level6-pair-rebase(history).

level6-history-window(history<[u32]:1,98304>, position<u64>) => (out<[u32]:1,98304>) :=
  slide := (position != 0u64) && (bits/and(position, 32767u64) == 0u64)
  out := (slide? | true => level6-rebased-history(history) | false => history).

level6-reference-insert(history<[u32]:1,98304>, position<u64>, bucket<u64>, prior<u32>) => (out<[u32]:1,98304>) :=
  ordinal := bits/and(position, 32767u64)
  node := bt-narrow32(bits/wrapping-add(32768u64, ordinal))
  earlier := bt-word32(prior)
  second := history[bits/wrapping-add(level6-chain-slot(earlier), 1u64)]
  packed := bt-narrow32(bits/or(earlier, bits/shift-left-wrap(bt-word32(second), 16u64)))
  ~indexed := history
  indexed[bits/wrapping-add(bucket, 1u64)] = node
  indexed[bits/wrapping-add(level6-chain-slot(position), 1u64)] = packed
  out := indexed.

''' + source[b:]

a = source.index('// The caller derives both origins')
b = source.index('level6-reference-chain(', a)
source = source[:a] + '''// Every rejected entry still spends one attempt. A pair can skip a ring
// access only when neither entry improves the match and its older link is live.
level6-reference-matches(input<[u8]>, base<u64>, tail-base<u64>, key<u32>, tail-key<u32>, has-tail<bool>, node<u64>) => (out<bool>) :=
  ending := prefix-readable(input, bits/wrapping-add(tail-base, node)) == tail-key
  out := ((ending && has-tail)?
    | true => prefix-readable(input, bits/wrapping-add(base, node)) == key
    | false => ending).

level6-reference-find-candidate(history<[u32]:1,98304>, input<[u8]>, base<u64>, tail-base<u64>, cutoff<u64>, key<u32>, tail-key<u32>, has-tail<bool>, node<u64>, attempts<u64>) => (out<level6-chain-candidate>) :=
  current := level6-reference-matches(input, base, tail-base, key, tail-key, has-tail, node)
  packed := ((!current && attempts > 1u64)? | true => history[bits/wrapping-add(level6-chain-slot(node), 1u64)] | false => 0u32)
  first := level6-pair-low(packed)
  next := level6-pair-high(packed)
  try-first := first > cutoff
  matched := (try-first? | true => level6-reference-matches(input, base, tail-base, key, tail-key, has-tail, first) | false => false)
  out := (current?
    | true => {node: node, remaining: attempts}
    | false => (matched?
      | true => {node: first, remaining: attempts - 1u64}
      | false => ((try-first && next > cutoff && attempts > 2u64)?
        | true => level6-reference-find-candidate(history, input, base, tail-base, cutoff, key, tail-key, has-tail, next, attempts - 2u64)
        | false => {node: 0u64, remaining: 0u64}))).

''' + source[b:]

old = '  next<u64> := (walk? | true => history[bits/wrapping-add(level6-chain-slot(candidate.node), 1u64)] | false => 0u16)'
new = '  next := (walk? | true => level6-pair-low(history[bits/wrapping-add(level6-chain-slot(candidate.node), 1u64)]) | false => 0u64)'
assert source.count(old) == 1
source = source.replace(old, new).replace('bt-word16(head)', 'bt-word32(head)')
(root / 'level6-reference-paired-predecessors.mec').write_text(source)
