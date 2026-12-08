"""Skip impossible tail matches using a five-byte index and four-byte ranks."""

from pathlib import Path


root = Path(__file__).resolve().parents[1]
source = (root / 'level6-reference-hoisted-predecessors.mec').read_text()
absolute = (root / 'level6-reference-absolute-pos.mec').read_text()
start = absolute.index('<absolute-level6-parsed-block> :=')
end = absolute.index('absolute-level6-reference-insert(', start)
state = absolute[start:end].replace('history<[u32]>', 'history<[u64]:1,163840>')

index = '''<absolute-level6-index-match> := <{node<u64> next<u64>}>

absolute-level6-index-slot(node<u64>) => (out<u64>) :=
  out := bits/wrapping-add(bits/and(bits/wrapping-sub(node, 1u64), 32767u64), 131073u64).

absolute-level6-current-word(input<[u8]>, position<u64>, available<u64>) => (out<u64>) :=
  out := ((available >= 8u64)?
    | true => word-readable(input, position)
    | false => bits/or(bt-word32(prefix-readable(input, position)), bits/shift-left-wrap(byte-readable(input, bits/wrapping-add(position, 4u64)), 32u64))).

absolute-level6-five-slot(word<u64>) => (out<u64>) :=
  key := bits/and(word, 1099511627775u64)
  hash := bits/shift-right-wrap(bits/wrapping-mul(key, 11400714819323198485u64), 48u64)
  out := bits/wrapping-add(hash, 65537u64).

absolute-level6-live-distance(node<u64>, previous<u64>) => (out<u64>) :=
  distance := bits/wrapping-sub(node, previous)
  out := ((previous != 0u64 && distance < 32768u64)? | true => distance | false => 0u64).

// Both links are relative to their own node. The full bucket's rank
// counts every original predecessor, including those skipped by the five-byte index.
absolute-level6-reference-insert(history<[u64]:1,163840>, node<u64>, bucket<u64>, five-slot<u64>, four<u64>, five<u64>) => (out<[u64]:1,163840>) :=
  rank := bits/and(bits/wrapping-add(bits/shift-right-wrap(four, 32u64), 1u64), 65535u64)
  previous := absolute-level6-live-distance(node, bits/and(four, 4294967295u64))
  grouped := absolute-level6-live-distance(node, five)
  links := bits/or(previous, bits/shift-left-wrap(grouped, 15u64))
  tagged := bits/or(bits/shift-left-wrap(bucket, 30u64), bits/shift-left-wrap(rank, 46u64))
  ~indexed := history
  indexed[bits/wrapping-add(bucket, 1u64)] = bits/or(node, bits/shift-left-wrap(rank, 32u64))
  indexed[five-slot] = node
  indexed[absolute-level6-index-slot(node)] = bits/or(links, tagged)
  out := indexed.

absolute-level6-index-reference-position(history<[u64]:1,163840>, input<[u8]>, position<u64>) => (out<[u64]:1,163840>) :=
  word := absolute-level6-current-word(input, position, sequence/length(input) - position)
  bucket := level6-reference-bucket(bt-narrow32(word), position)
  five-slot := absolute-level6-five-slot(word)
  out := absolute-level6-reference-insert(history, bits/wrapping-add(position, 1u64), bucket, five-slot, history[bits/wrapping-add(bucket, 1u64)], history[five-slot]).

absolute-level6-index-reference-range(history<[u64]:1,163840>, input<[u8]>, position<u64>, stop<u64>) => (out<[u64]:1,163840>) :=
  out := ((position < stop)?
    | true => absolute-level6-index-reference-range(absolute-level6-index-reference-position(history, input, position), input, bits/wrapping-add(position, 1u64), stop)
    | false => history).

absolute-level6-skip-reference(history<[u64]:1,163840>, input<[u8]>, position<u64>, stop<u64>, input-length<u64>) => (out<[u64]:1,163840>) :=
  out := ((position < stop && input-length - stop >= 5u64)?
    | true => absolute-level6-index-reference-range(history, input, position, stop)
    | false => history).

absolute-level6-reference-first(history<[u64]:1,163840>, input<[u8]>, key<u32>, cutoff<u64>, node<u64>, attempts<u64>) => (out<u64>) :=
  entry := history[absolute-level6-index-slot(node)]
  link := bits/and(entry, 32767u64)
  next := (((link != 0u64) && (link < bits/wrapping-sub(node, cutoff)))? | true => bits/wrapping-sub(node, link) | false => 0u64)
  match := prefix-readable(input, bits/wrapping-sub(node, 1u64)) == key
  out := (match?
    | true => node
    | false => ((attempts > 1u64 && next > cutoff)?
      | true => absolute-level6-reference-first(history, input, key, cutoff, next, attempts - 1u64)
      | false => 0u64)).

// A longer match must agree on the fifth byte. The secondary chain may
// contain hash collisions, so keep the full bucket, depth and byte checks.
absolute-level6-reference-five(history<[u64]:1,163840>, input<[u8]>, bucket<u64>, key<u32>, cutoff<u64>, before<u64>, rank<u64>, attempts<u64>, tail-at<u64>, tail-key<u32>, node<u64>) => (out<absolute-level6-index-match>) :=
  entry := history[absolute-level6-index-slot(node)]
  link := bits/and(bits/shift-right-wrap(entry, 15u64), 32767u64)
  next := (((link != 0u64) && (link < bits/wrapping-sub(node, cutoff)))? | true => bits/wrapping-sub(node, link) | false => 0u64)
  same-bucket := bits/and(bits/shift-right-wrap(entry, 30u64), 65535u64) == bucket
  depth := bits/and(bits/wrapping-sub(rank, bits/shift-right-wrap(entry, 46u64)), 65535u64)
  exhausted := same-bucket && depth >= attempts
  eligible := same-bucket && node < before && !exhausted
  prior := bits/wrapping-sub(node, 1u64)
  same-tail := (eligible? | true => prefix-readable(input, bits/wrapping-add(prior, tail-at)) == tail-key | false => false)
  matched := (same-tail? | true => prefix-readable(input, prior) == key | false => false)
  out := (matched?
    | true => {node: node, next: next}
    | false => ((!exhausted && next > cutoff)?
      | true => absolute-level6-reference-five(history, input, bucket, key, cutoff, before, rank, attempts, tail-at, tail-key, next)
      | false => {node: 0u64, next: 0u64})).

absolute-level6-reference-tail(history<[u64]:1,163840>, input<[u8]>, position<u64>, bucket<u64>, key<u32>, cutoff<u64>, before<u64>, rank<u64>, attempts<u64>, node<u64>, best<u64>, distance<u64>, maximum<u64>, nice<u64>) => (out<level6-match>) :=
  visit := (best < nice) && (node > cutoff)
  tail-at := bt-saturating-sub(best, 3u64)
  tail-key := (visit? | true => prefix-readable(input, bits/wrapping-add(position, tail-at)) | false => 0u32)
  candidate := (visit?
    | true => absolute-level6-reference-five(history, input, bucket, key, cutoff, before, rank, attempts, tail-at, tail-key, node)
    | false => {node: 0u64, next: 0u64})
  prior := bits/wrapping-sub(candidate.node, 1u64)
  known := ((tail-at <= 4u64)? | true => tail-at + 4u64 | false => 4u64)
  length := ((candidate.node != 0u64)? | true => extend-length(input, position, prior, known, maximum) | false => best)
  better := length > best
  found := (better? | true => length | false => best)
  chosen := (better? | true => bits/wrapping-sub(position, prior) | false => distance)
  out := ((candidate.next > cutoff && found < nice)?
    | true => absolute-level6-reference-tail(history, input, position, bucket, key, cutoff, before, rank, attempts, candidate.next, found, chosen, maximum, nice)
    | false => {length: found, distance: chosen}).

absolute-level6-reference-search(history<[u64]:1,163840>, input<[u8]>, position<u64>, floor<u64>, attempts<u64>, maximum<u64>, nice<u64>) => (out<absolute-level6-search-result>) :=
  node := bits/wrapping-add(position, 1u64)
  cutoff := bt-saturating-sub(node, 32768u64)
  word := absolute-level6-current-word(input, position, maximum)
  key := bt-narrow32(word)
  bucket := level6-reference-bucket(key, position)
  five-slot := absolute-level6-five-slot(word)
  four := history[bits/wrapping-add(bucket, 1u64)]
  five := history[five-slot]
  head := bits/and(four, 4294967295u64)
  rank := bits/shift-right-wrap(four, 32u64)
  first := ((floor < 4u64 && head > cutoff && floor < nice)?
    | true => absolute-level6-reference-first(history, input, key, cutoff, head, attempts)
    | false => 0u64)
  prior := bits/wrapping-sub(first, 1u64)
  initial := ((first != 0u64)? | true => extend-length(input, position, prior, 4u64, maximum) | false => floor)
  distance := ((first != 0u64)? | true => bits/wrapping-sub(position, prior) | false => 0u64)
  before := ((first != 0u64)? | true => first | false => node)
  match := ((initial >= 4u64 && initial < nice && five > cutoff)?
    | true => absolute-level6-reference-tail(history, input, position, bucket, key, cutoff, before, rank, attempts, five, initial, distance, maximum, nice)
    | false => {length: initial, distance: distance})
  indexed := absolute-level6-reference-insert(history, node, bucket, five-slot, four, five)
  out := {history: indexed, length: match.length, distance: match.distance}.

'''
start = absolute.index('\nabsolute-level6-reference-probe(') + 1
end = absolute.index('level6-sampled-anchor-count(', start)
parser = absolute[start:end].replace('history<[u32]>', 'history<[u64]:1,163840>')
parser = parser.replace('history := [0u32 | i <- 0u64..=131071u64]', 'history := absolute-level6-zero-index()')
parser = parser.replace('minimum := optimal-minimum-match(input, begin, stop - begin)', 'minimum := level6-four-byte-minimum(optimal-minimum-match(input, begin, stop - begin))')
parser += '''absolute-level6-zero-index() => (out<[u64]:1,163840>) :=
  out := [0u64 | i <- 0u64..=163839u64].

'''
combined = (state + index + parser).replace('absolute-level6', 'level6-fifth')
marker = 'level6-reference-compress-mixed(input<[u8]>'
assert source.count(marker) == 1
source = source.replace(marker, combined + marker)
old = '    | false => level6-reference-compress(input, output)).'
assert source.count(old) == 1
source = source.replace(old, '''    | false => ((length >= 65536u64 && length <= 4294967295u64)?
      | true => level6-fifth-reference-compress(input, output)
      | false => level6-reference-compress(input, output))).''')
(root / 'level6-reference-fifth-byte-index.mec').write_text(source)
