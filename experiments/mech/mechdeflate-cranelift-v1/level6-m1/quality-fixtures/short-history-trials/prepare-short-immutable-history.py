"""Precompute short predecessor links so the lazy parse borrows the index."""

from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = (root / 'level6-reference-shared-short-buckets.mec').read_text()
a = source.index('<level6-small-probe>')
b = source.index('level6-reference-compress-mixed(', a)
small = source[a:b]
a1 = small.index('level6-small-probe-position(')
b1 = small.index('level6-reference-exact-small(', a1)
small = small[:a1] + '''// Every readable position has an incoming link captured before that
// position's insertion. A match that skips indexing at the end also
// leaves no later readable probe, so future insertions cannot affect it.
level6-small-probe-position(history<[u32]:1,6144>, input<[u8]>, position<u64>, floor<u64>, attempts<u64>, maximum<u64>) => (out<level6-match>) :=
  entry<u64> := history[bits/wrapping-add(position, 4097u64)]
  bucket := bits/shift-right-wrap(entry, 16u64)
  previous := bits/and(entry, 65535u64)
  key := prefix-readable(input, position)
  out := level6-small-chain(history, input, position, bucket, key, previous, attempts, floor, 0u64, maximum, bt-minimum(maximum, 65u64)).

level6-small-probe-ready(history<[u32]:1,6144>, input<[u8]>, position<u64>, input-length<u64>, floor<u64>, attempts<u64>) => (out<level6-match>) :=
  maximum := bt-minimum(input-length - position, 258u64)
  out := ((maximum >= 5u64)?
    | true => level6-small-probe-position(history, input, position, floor, attempts, maximum)
    | false => {length: floor, distance: 0u64}).

<level6-small-position> := <{position<u64> length<u64> distance<u64>}>

level6-small-seek-match(input<[u8]>, history<[u32]:1,6144>, position<u64>, input-length<u64>, minimum<u64>) => (out<level6-small-position>) :=
  more := (input-length - position) >= 5u64
  match := (more?
    | true => level6-small-probe-ready(history, input, position, input-length, minimum - 1u64, 35u64)
    | false => {length: 0u64, distance: 0u64})
  out := ((more && match.length < minimum)?
    | true => level6-small-seek-match(input, history, position + 1u64, input-length, minimum)
    | false => {position: position, length: match.length, distance: match.distance}).

level6-small-lazy(input<[u8]>, history<[u32]:1,6144>, position<u64>, input-length<u64>, length<u64>, distance<u64>) => (out<level6-small-position>) :=
  look := length < bt-minimum(input-length - position, 65u64)
  floor := ((distance <= 4u64 && length != 4u64)? | true => length | false => length - 1u64)
  next := (look?
    | true => level6-small-probe-ready(history, input, position + 1u64, input-length, floor, 17u64)
    | false => {length: 0u64, distance: 0u64})
  defer := level6-reference-prefers-next(length, distance, next.length, next.distance)
  out := (defer?
    | true => level6-small-lazy(input, history, position + 1u64, input-length, next.length, next.distance)
    | false => {position: position, length: length, distance: distance}).

level6-small-collect(input<[u8]>, history<[u32]:1,6144>, tokens<[u64]>, position<u64>, length<u64>, minimum<u64>) => (out<[u64]>) :=
  match := level6-small-seek-match(input, history, position, length, minimum)
  found := match.length >= minimum
  out := (found?
    | true => level6-small-record(input, history, tokens, length, minimum,
        level6-small-lazy(input, history, match.position, length, match.length, match.distance))
    | false => tokens).

level6-small-record(input<[u8]>, history<[u32]:1,6144>, tokens<[u64]>, length<u64>, minimum<u64>, chosen<level6-small-position>) => (out<[u64]>) :=
  next := sequence/append(tokens, level6-period-token(chosen.position, chosen.length, chosen.distance))
  out := level6-small-collect(input, history, next, chosen.position + chosen.length, length, minimum).

''' + small[b1:]
# Keep the recursive call in one function for the compiler's Tail admission.
small = small.replace('''  out := (found?
    | true => level6-small-record(input, history, tokens, length, minimum,
        level6-small-lazy(input, history, match.position, length, match.length, match.distance))
    | false => tokens).

level6-small-record(input<[u8]>, history<[u32]:1,6144>, tokens<[u64]>, length<u64>, minimum<u64>, chosen<level6-small-position>) => (out<[u64]>) :=
  next := sequence/append(tokens, level6-period-token(chosen.position, chosen.length, chosen.distance))
  out := level6-small-collect(input, history, next, chosen.position + chosen.length, length, minimum).''', '''  chosen := (found?
    | true => level6-small-lazy(input, history, match.position, length, match.length, match.distance)
    | false => match)
  next := (found? | true => sequence/append(tokens, level6-period-token(chosen.position, chosen.length, chosen.distance)) | false => tokens)
  out := (found?
    | true => level6-small-collect(input, history, next, chosen.position + chosen.length, length, minimum)
    | false => next).''')
small = small.replace('  history := level6-zero-small-history()', '  history := level6-small-index-range(level6-zero-small-history(), input, 0u64, bt-saturating-sub(length, 4u64))')
small = small[small.index('<level6-small-candidate>'):]
(root / 'level6-reference-short-immutable-history.mec').write_text(source[:a] + small + source[b:])
