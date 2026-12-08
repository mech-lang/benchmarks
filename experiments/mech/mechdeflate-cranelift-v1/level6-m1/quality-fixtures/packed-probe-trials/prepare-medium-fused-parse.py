"""Fuse the literal scan and deferred match into one bounded traversal."""

from argparse import ArgumentParser
from pathlib import Path


def replace_once(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


CONSUME = """<level6-medium-tallied> := <{history<[u16]:1,75856> tokens<[u64]>}>
<level6-medium-turn> := <{history<[u16]:1,75856> tokens<[u64]> position<u64> pending<u64>}>

// A pending word belongs to the preceding position. Exactly one probe
// decides whether to accept it, replace it, or continue a literal run.
level6-medium-turn(history<[u16]:1,75856>, input<[u8]>, tokens<[u64]>, position<u64>, end<u64>, minimum<u64>, pending<u64>) => (out<level6-medium-turn>) :=
  held := pending != 0u64
  old-length := bits/shift-right-wrap(pending, 16u64)
  old-distance := bits/and(pending, 65535u64)
  old-floor := ((old-distance <= 4u64 && old-length != 4u64)? | true => old-length | false => bits/wrapping-sub(old-length, 1u64))
  floor := (held? | true => old-floor | false => minimum - 1u64)
  attempts := (held? | true => 17u64 | false => 35u64)
  available := end - position
  probe := (available >= 5u64?
    | true => level6-medium-probe-position(history, input, position, bt-minimum(available, 258u64), floor, attempts)
    | false => {history: history, word: 0u64})
  next-length := bits/shift-right-wrap(probe.word, 16u64)
  next-distance := bits/and(probe.word, 65535u64)
  defer := held && level6-reference-prefers-next(old-length, old-distance, next-length, next-distance)
  previous := held && !defer
  found := previous || next-distance != 0u64
  choice := (previous? | true => pending | false => probe.word)
  at := (previous? | true => bits/wrapping-sub(position, 1u64) | false => position)
  length := bits/shift-right-wrap(choice, 16u64)
  distance := bits/and(choice, 65535u64)
  accept := found && (previous || length >= bt-minimum(available, 65u64))
  literal := defer || !found
  literal-at := (defer? | true => bits/wrapping-sub(position, 1u64) | false => position)
  counted := (literal? | true => level6-medium-increment(probe.history, byte-readable(input, literal-at)) | false => probe.history)
  stop := bits/wrapping-add(at, length)
  refill := accept && bits/wrapping-sub(end, stop) >= 5u64
  indexed := (refill? | true => level6-medium-refill(counted, input, position + 1u64, stop) | false => counted)
  result := (accept? | true => level6-medium-tally-match(indexed, length, distance) | false => indexed)
  next := (accept? | true => sequence/append(tokens, level6-period-token(at, length, distance)) | false => tokens)
  step := (accept? | true => stop | false => position + 1u64)
  carry := (found && !accept? | true => choice | false => 0u64)
  out := {history: result, tokens: next, position: step, pending: carry}.

level6-medium-parse(history<[u16]:1,75856>, input<[u8]>, tokens<[u64]>, position<u64>, end<u64>, minimum<u64>, pending<u64>) => (out<level6-medium-tallied>) :=
  more := end - position >= 5u64 || pending != 0u64
  step := (more?
    | true => level6-medium-turn(history, input, tokens, position, end, minimum, pending)
    | false => {history: level6-medium-tally-tail(history, input, position, end), tokens: tokens, position: end, pending: 0u64})
  out := (more?
    | true => level6-medium-parse(step.history, input, step.tokens, step.position, end, minimum, step.pending)
    | false => {history: step.history, tokens: step.tokens}).

"""


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('origin', type=Path)
    cli.add_argument('destination', type=Path)
    cli.add_argument('--preindex', action='store_true')
    args=cli.parse_args()
    source = args.origin.read_text()
    first = source.index('level6-medium-seek(history')
    last = source.index('level6-medium-empty-history()',first)
    source = source[:first]+CONSUME+source[last:]
    source = replace_once(source,
        'level6-medium-parse(history, input, tokens, 0u64, length, minimum)',
        'level6-medium-parse(history, input, tokens, 0u64, length, minimum, 0u64)')
    if args.preindex:
        source = replace_once(source,
            '''  bucket := bits/wrapping-add(level6-reference-bucket(bt-narrow32(query), position), 1u64)
  head := history[bucket]
  node := bt-word16(head)''',
            '''  slot := bits/wrapping-add(position, 65537u64)
  node := bt-word16(history[slot])''')
        source = replace_once(source,
            '  out := {history: level6-medium-insert(history, bucket, position, head), word: match}.',
            '  out := {history: history, word: match}.')
        source = replace_once(source,
            '''  refill := accept && bits/wrapping-sub(end, stop) >= 5u64
  indexed := (refill? | true => level6-medium-refill(counted, input, position + 1u64, stop) | false => counted)
  result := (accept? | true => level6-medium-tally-match(indexed, length, distance) | false => indexed)''',
            '  result := (accept? | true => level6-medium-tally-match(counted, length, distance) | false => counted)')
        source = replace_once(source, '  history := level6-medium-increment(initial, 256u64)',
            '''  first := level6-medium-insert(initial, 1u64, 0u64, 0u16)
  indexed := level6-medium-refill(first, input, 1u64, length - 4u64)
  history := level6-medium-increment(indexed, 256u64)''')
    args.destination.write_text(source)


if __name__=='__main__':
    main()
