"""Separate consecutive rejected predecessors from match extension."""

from pathlib import Path
import sys


HELPERS = """// A failed predecessor leaves the match floor unchanged. Keep its
// mask or ending word in registers until a candidate survives.
level6-medium-eligible-prefix(history<[u16]:1,75856>, input<[u8]>, position<u64>, query<u64>, required<u64>, node<u64>, attempts<u64>) => (out<u64>) :=
  live := node != 0u64 && node <= position
  prior := bits/wrapping-sub(node, 1u64)
  difference := (live? | true => bits/xor(query, word-readable(input, prior)) | false => 0u64)
  matched := live && bits/and(difference, required) == 0u64
  follow := live && !matched && attempts > 1u64
  next := (follow? | true => bt-word16(history[bits/wrapping-add(65536u64, node)]) | false => 0u64)
  matched-width := (difference == 0u64? | true => 8u64 | false => bits/shift-right-wrap(bits/trailing-zeros(difference), 3u64))
  record := bits/or(bits/shift-left-wrap(matched-width, 24u64), bits/or(bits/shift-left-wrap(attempts, 16u64), node))
  out := (matched?
    | true => record
    | false => (next != 0u64?
      | true => level6-medium-eligible-prefix(history, input, position, query, required, next, attempts - 1u64)
      | false => 0u64)).

level6-medium-eligible-ending(history<[u16]:1,75856>, input<[u8]>, position<u64>, query<u64>, tail<u64>, ending<u32>, node<u64>, attempts<u64>) => (out<u64>) :=
  live := node != 0u64 && node <= position
  prior := bits/wrapping-sub(node, 1u64)
  near := (live? | true => prefix-readable(input, bits/wrapping-add(prior, tail)) == ending | false => false)
  matched := (near? | true => word-readable(input, prior) == query | false => false)
  follow := live && !matched && attempts > 1u64
  next := (follow? | true => bt-word16(history[bits/wrapping-add(65536u64, node)]) | false => 0u64)
  out := (matched?
    | true => bits/or(bits/shift-left-wrap(attempts, 16u64), node)
    | false => (next != 0u64?
      | true => level6-medium-eligible-ending(history, input, position, query, tail, ending, next, attempts - 1u64)
      | false => 0u64)).

level6-medium-wide-candidate(history<[u16]:1,75856>, input<[u8]>, position<u64>, query<u64>, node<u64>, attempts<u64>, best<u64>) => (out<u64>) :=
  longer := best >= 8u64
  mask-shift := bits/wrapping-sub(56u64, bits/shift-left-wrap(best, 3u64))
  required := bits/shift-right-wrap(18446744073709551615u64, mask-shift)
  tail := bits/wrapping-sub(best, 3u64)
  out := (longer?
    | true => level6-medium-eligible-ending(history, input, position, query, tail, prefix-readable(input, position + tail), node, attempts)
    | false => level6-medium-eligible-prefix(history, input, position, query, required, node, attempts)).

level6-medium-wide-walk(history<[u16]:1,75856>, input<[u8]>, position<u64>, query<u64>, maximum<u64>, nice<u64>, node<u64>, attempts<u64>, best<u64>, distance<u64>) => (out<u64>) :=
  visiting := node != 0u64 && best < nice
  found := (visiting? | true => level6-medium-wide-candidate(history, input, position, query, node, attempts, best) | false => 0u64)
  ordinal := bits/and(found, 65535u64)
  interim := bits/shift-right-wrap(found, 24u64)
  remaining := bits/and(bits/shift-right-wrap(found, 16u64), 255u64)
  prior := bits/wrapping-sub(ordinal, 1u64)
  exact := interim != 0u64 && interim < 8u64
  room := ((best >= 8u64 && best <= 11u64)? | true => best + 1u64 | false => 8u64)
  extending := ordinal != 0u64 && !exact
  length := (exact? | true => interim | false => (extending? | true => extend-length(input, position, prior, room, maximum) | false => best))
  improved := length > best
  result := (improved? | true => length | false => best)
  offset := (improved? | true => bits/wrapping-sub(position, prior) | false => distance)
  follow := remaining > 1u64 && result < nice
  next := (follow? | true => bt-word16(history[bits/wrapping-add(65536u64, ordinal)]) | false => 0u64)
  out := (next != 0u64?
    | true => level6-medium-wide-walk(history, input, position, query, maximum, nice, next, remaining - 1u64, result, offset)
    | false => bits/or(bits/shift-left-wrap(result, 16u64), offset)).

"""


def main():
    origin,destination=map(Path,sys.argv[1:])
    source=origin.read_text()
    marker='level6-medium-probe-position(history<'
    assert source.count(marker)==1
    source=source.replace(marker,HELPERS+marker)
    first=source.index('  tail := ((node != 0u64',source.index(marker))
    end=source.index('\n  out := {history:',first)
    old=source[first:end]
    assert 'level6-medium-walk' in old and 'match :=' in old
    replacement="""  match := (maximum >= 8u64?
    | true => level6-medium-wide-walk(history, input, position, query, maximum, nice, node, attempts, floor, 0u64)
    | false => level6-medium-walk(history, input, position, query, maximum, nice, node, attempts, floor, 0u64, 0u64, 0u32))"""
    destination.write_text(source[:first]+replacement+source[end:])


if __name__=='__main__':
    main()
