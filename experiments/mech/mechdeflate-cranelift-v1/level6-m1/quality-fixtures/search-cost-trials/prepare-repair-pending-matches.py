"""Test a smaller candidate set with backward repair of one pending match."""

from pathlib import Path
import sys


REPAIR = """<level6-pending-step> := <{tokens<[u64]> floor<u64> word<u64>}>

// A backwards word comparison covers the latest eight bytes first.
// A mismatch keeps only equal bytes above its highest differing bit.
level6-pending-common-left(input<[u8]>, position<u64>, prior<u64>, room<u64>, matched<u64>) => (out<u64>) :=
  left := bits/wrapping-sub(room, matched)
  wide := left >= 8u64
  edge := bits/wrapping-sub(position, matched)
  other := bits/wrapping-sub(prior, matched)
  difference := (wide?
    | true => bits/xor(word-readable(input, bits/wrapping-sub(edge, 8u64)), word-readable(input, bits/wrapping-sub(other, 8u64)))
    | false => (left != 0u64?
      | true => bits/xor(byte-readable(input, bits/wrapping-sub(edge, 1u64)), byte-readable(input, bits/wrapping-sub(other, 1u64)))
      | false => 0u64))
  count := (wide? | true => 8u64 | false => 1u64)
  out := (left == 0u64?
    | true => matched
    | false => (difference == 0u64?
      | true => level6-pending-common-left(input, position, prior, room, matched + count)
      | false => (wide? | true => matched + bits/shift-right-wrap(bits/leading-zeros(difference), 3u64) | false => matched))).

level6-pending-price(length<u64>, distance<u64>) => (out<u64>) :=
  gain<u64> := level6-short-base-gain[bits/wrapping-add(length, 1u64)]
  offset := bits/wrapping-sub(62u64, bits/leading-zeros(bits/or(bits/wrapping-sub(distance, 1u64), 3u64)))
  out := (length >= 3u64? | true => bits/wrapping-sub(gain + length + 47u64, offset) | false => 48u64).

level6-pending-choice(reclaim<u64>, at<u64>, length<u64>, distance<u64>, old-at<u64>, old-length<u64>, old-distance<u64>) => (out<u64>) :=
  start := bits/wrapping-sub(at, reclaim)
  left := bt-minimum(bt-saturating-sub(start, old-at), old-length)
  keep := (left >= 3u64? | true => left | false => 0u64)
  score := bits/wrapping-add(level6-pending-price(keep, old-distance), level6-pending-price(length + reclaim, distance))
  packed := bits/or(bits/shift-left-wrap(reclaim, 9u64), keep)
  out := bits/or(bits/shift-left-wrap(score, 16u64), packed).

level6-pending-accept(input<[u8]>, tokens<[u64]>, floor<u64>, pending<u64>, incoming<u64>) => (out<level6-pending-step>) :=
  at := bits/shift-right-wrap(incoming, 25u64)
  length := bits/and(incoming, 511u64)
  distance := bits/and(bits/shift-right-wrap(incoming, 9u64), 65535u64)
  old-at := bits/shift-right-wrap(pending, 25u64)
  old-length := bits/and(pending, 511u64)
  old-distance := bits/and(bits/shift-right-wrap(pending, 9u64), 65535u64)
  old-end := old-at + old-length
  room := bt-minimum(24u64, bt-minimum(258u64 - length, bt-minimum(at - floor, at - distance)))
  gap := at - old-end
  reach := (gap < 24u64? | true => level6-pending-common-left(input, at, at - distance, room, 0u64) | false => 0u64)
  literal := bt-minimum(reach, gap)
  current := level6-pending-choice(0u64, at, length, distance, old-at, old-length, old-distance)
  reclaim := (reach != 0u64? | true => level6-pending-choice(reach, at, length, distance, old-at, old-length, old-distance) | false => 0u64)
  other := (literal != reach && literal != 0u64? | true => level6-pending-choice(literal, at, length, distance, old-at, old-length, old-distance) | false => 0u64)
  choice := bt-maximum(current, bt-maximum(reclaim, other))
  keep := bits/and(choice, 511u64)
  back := bits/and(bits/shift-right-wrap(choice, 9u64), 127u64)
  out := {tokens: (keep != 0u64? | true => sequence/append(tokens, level6-period-token(old-at, keep, old-distance)) | false => tokens), floor: (keep != 0u64? | true => old-at + keep | false => floor), word: level6-period-token(at - back, length + back, distance)}.

level6-pending-repair(input<[u8]>, raw<[u64]>, at<u64>, count<u64>, tokens<[u64]>, floor<u64>, pending<u64>) => (out<[u64]>) :=
  more := at < count
  incoming := (more? | true => huff-get64(raw, at) | false => 0u64)
  step := ((more && pending != 0u64)?
    | true => level6-pending-accept(input, tokens, floor, pending, incoming)
    | false => {tokens: tokens, floor: floor, word: incoming})
  out := (more?
    | true => level6-pending-repair(input, raw, at + 1u64, count, step.tokens, step.floor, step.word)
    | false => (pending != 0u64? | true => sequence/append(tokens, pending) | false => tokens)).

"""


def once(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)


def main():
    origin,destination=map(Path,sys.argv[1:])
    source=origin.read_text()
    top=source.index('<level6-recent-probe>')
    end=source.index('// The two 32-bit price lanes',top)
    body=source[top:end].replace('[u64]:1,49472','[u64]:1,49152')
    body=once(body,'0u64..=49471u64','0u64..=49151u64')
    body=once(body,'281474976710655u64','4294967295u64')
    body=once(body,'  room := bt-minimum(2u64, bt-minimum(bt-minimum(position - covered, prior), 258u64 - length))\n  recovered := level6-recent-back(input, position, prior, room)',
                     '  recovered := 0u64')
    original='''  literal := level6-recent-tally-gap(indexed, input, covered, start)
  tallied := level6-recent-tally-match(literal, length, distance)
  out := {history: tallied, tokens: sequence/append(tokens, level6-period-token(start, length, distance)), position: next}.'''
    body=once(body,original,'  out := {history: indexed, tokens: sequence/append(tokens, level6-period-token(start, length, distance)), position: next}.')
    body=once(body,'{history: level6-recent-tally-gap(first.history, input, covered, end), tokens: tokens, position: end}',
                     '{history: first.history, tokens: tokens, position: end}')
    # The tally now reads the finalized matches after a pending edge is repaired.
    a=body.index('level6-recent-increment(history<')
    b=body.index('level6-recent-match-length(input<',a)
    body=body[:a]+body[b:]
    a=body.index('level6-recent-back(input<')
    b=body.index('// Within one query',a)
    body=body[:a]+body[b:]
    helper=REPAIR.replace('bt-maximum(current, bt-maximum(reclaim, other))',
                          '(current >= reclaim? | true => (current >= other? | true => current | false => other) | false => (reclaim >= other? | true => reclaim | false => other))')
    begin=source.index('level6-compress-medium(input<',end)
    first=source.index('  initial :=',begin)
    last=source.index('  out := ((stream.bitcount',first)
    flush='''  parsed := level6-recent-parse-stream(level6-recent-empty-history(), input, sequence/with-capacity(0u64, length / 3u64), 0u64, length)
  count := sequence/length(parsed.tokens)
  tokens := level6-pending-repair(input, parsed.tokens, 0u64, count, sequence/with-capacity(0u64, count), 0u64, 0u64)
  initial := [((i == 256u64)? | true => 1u32 | false => 0u32) | i <- 0u64..=319u64]
  freqs := level6-small-frequencies(input, tokens, initial, 0u64, 0u64, length, 0u64, sequence/length(tokens))
  fixed := sequence/reserve(deflate-fixed-main-codewords, 0u64)
  bytes := sequence/reserve(output, deflate-compress-bound(length))
  stream := level6-flush-adaptive(bytes, 0u64, 0u64, input, 0u64, length, tokens, freqs, fixed, 1u64)
'''
    destination.write_text(source[:top]+body+helper+source[begin:first]+flush+source[last:])


if __name__=='__main__':
    main()
