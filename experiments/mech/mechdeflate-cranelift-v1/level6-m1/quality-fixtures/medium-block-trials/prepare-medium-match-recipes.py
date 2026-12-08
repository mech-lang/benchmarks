"""Reuse the match symbols already computed by the medium-block tally."""

from pathlib import Path
import re
import sys


origin, destination = map(Path, sys.argv[1:])
source = origin.read_text()
old='minimum := level6-initial-minimum(input, begin, stop - begin)'
assert source.count(old) == 1
source=source.replace(old, 'minimum := level6-four-byte-minimum(optimal-minimum-match(input, begin, stop - begin))')
old_tally = re.search(r'^level6-medium-tally-match\([^\n]+\n.+?(?=\n\n)',source,re.M|re.S)[0]
tally = """// Positions fit in 14 bits. Cache the 17-bit length recipe and
// the five-bit distance class in the unused upper token bits.
level6-medium-record-match(history<[u16]:1,75856>, tokens<[u64]>, position<u64>, length<u64>, distance<u64>) => (out<([u16]:1,75856,[u64])>) :=
  recipe := bt-word32(huff-get32(deflate-packed-writer-recipes, length))
  symbol := bits/and(recipe, 511u64)
  offset-slot := optimal-offset-slot(distance, deflate-table-offset-slots)
  first := level6-medium-increment(history, symbol)
  tallied := level6-medium-increment(first, bits/wrapping-add(288u64, offset-slot))
  token := level6-period-token(position, length, distance)
  fields := bits/or(bits/shift-left-wrap(recipe, 39u64), bits/shift-left-wrap(offset-slot, 57u64))
  out := (tallied, sequence/append(tokens, bits/or(token, fields)))."""
source=source.replace(old_tally,tally)
old_parse = """  next := (more?
    | true => sequence/append(tokens, level6-period-token(picked.position, length, distance))
    | false => tokens)
  out := (more?
    | true => level6-medium-parse(level6-medium-tally-match(indexed, length, distance), input, next, stop, end, minimum)
    | false => {history: indexed, tokens: next})."""
new_parse = """  (tallied, next) := (more?
    | true => level6-medium-record-match(indexed, tokens, picked.position, length, distance)
    | false => (indexed, tokens))
  out := (more?
    | true => level6-medium-parse(tallied, input, next, stop, end, minimum)
    | false => {history: indexed, tokens: next})."""
assert source.count(old_parse)==1
source=source.replace(old_parse,new_parse)
old_writer = re.search(r'^level6-write-tokens\([^\n]+\n.+?(?=\n\n)',source,re.M|re.S)[0]
writer = old_writer.replace('level6-write-tokens(', 'level6-medium-write-tokens(')
writer = writer.replace('bits/shift-right-wrap(token, 25u64)','bits/and(bits/shift-right-wrap(token, 25u64), 16383u64)')
writer = writer.replace(
    'bt-word32(huff-get32(deflate-packed-writer-recipes, length)), level6-offset-slot(distance)',
    'bits/and(bits/shift-right-wrap(token, 39u64), 131071u64), bits/shift-right-wrap(token, 57u64)')
marker='level6-medium-write-compressed(bytes<'
assert source.count(marker)==1
source=source.replace(marker,writer+'\n\n'+marker)
old_call='''  out := ((count >= 1024u64)?
    | true => level6-write-coded(header, input, 0u64, end, tokens, words, count)
    | false => level6-write-tokens(header.bytes, header.bitbuf, header.bitcount, input, 0u64, end, 0u64, tokens, words, 0u64, count)).'''
new_call='''  out := level6-medium-write-tokens(header.bytes, header.bitbuf, header.bitcount, input, 0u64, end, 0u64, tokens, words, 0u64, count).'''
assert source.count(old_call)==1
destination.write_text(source.replace(old_call,new_call))
