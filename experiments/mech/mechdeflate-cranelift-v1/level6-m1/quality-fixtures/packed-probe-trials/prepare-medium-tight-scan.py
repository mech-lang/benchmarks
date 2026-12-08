"""Treat the dictionary's internal predecessor invariant as a scan invariant."""

from pathlib import Path
import sys


def replace_once(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)


def main():
    origin,destination=map(Path,sys.argv[1:])
    source=origin.read_text()
    start=source.index('level6-medium-eligible-prefix(history<')
    end=source.index('level6-medium-wide-candidate(history<',start)
    scans=source[start:end]
    assert scans.count('  live := node != 0u64 && node <= position\n')==2
    scans=scans.replace('  live := node != 0u64 && node <= position\n','')
    scans=scans.replace('position<u64>, query<u64>', 'query<u64>')
    scans=scans.replace('history, input, position, query','history, input, query')
    scans=replace_once(scans,
        '  difference := (live? | true => bits/xor(query, word-readable(input, prior)) | false => 0u64)',
        '  difference := bits/xor(query, word-readable(input, prior))')
    scans=scans.replace('matched := live && bits/and','matched := bits/and')
    scans=replace_once(scans,
        '  near := (live? | true => prefix-readable(input, bits/wrapping-add(prior, tail)) == ending | false => false)',
        '  near := prefix-readable(input, bits/wrapping-add(prior, tail)) == ending')
    scans=scans.replace('follow := live && !matched', 'follow := !matched')
    defer="""  matched-width := (difference == 0u64? | true => 8u64 | false => bits/shift-right-wrap(bits/trailing-zeros(difference), 3u64))
  record := bits/or(bits/shift-left-wrap(matched-width, 24u64), bits/or(bits/shift-left-wrap(attempts, 16u64), node))
  out := (matched?
    | true => record"""
    scans=replace_once(scans,defer,'''  out := (matched?
    | true => level6-medium-prefix-record(difference, node, attempts)''')
    record="""// The entry and loop edge call with a nonzero ordinal from this block.
// Every insertion links to an older ordinal. Byte reads retain their
// checked span even when the pointer tests can move out of the scan.
level6-medium-prefix-record(difference<u64>, node<u64>, attempts<u64>) => (out<u64>) :=
  width := (difference == 0u64? | true => 8u64 | false => bits/shift-right-wrap(bits/trailing-zeros(difference), 3u64))
  out := bits/or(bits/shift-left-wrap(width, 24u64), bits/or(bits/shift-left-wrap(attempts, 16u64), node)).

"""
    candidate=source[end:]
    candidate=replace_once(candidate,'level6-medium-eligible-ending(history, input, position, query','level6-medium-eligible-ending(history, input, query')
    candidate=replace_once(candidate,'level6-medium-eligible-prefix(history, input, position, query','level6-medium-eligible-prefix(history, input, query')
    destination.write_text(source[:start]+record+scans+candidate)


if __name__=='__main__':
    main()
