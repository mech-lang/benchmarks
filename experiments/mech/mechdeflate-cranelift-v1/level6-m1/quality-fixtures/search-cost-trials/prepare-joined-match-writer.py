"""Write the last literal group and its following match together when they fit."""

from pathlib import Path
import re
import sys


HELPER = """// The last literal group normally fits in the same bit word as its
// following match. Retain the two writes for wider dynamic code lengths.
level6-join-literal-match(bytes<[u8]>, bitbuf<u64>, bitcount<u64>, input<[u8]>, position<u64>, stop<u64>, words<[u32]>, code<u64>, width<u64>) => (out<path-written>) :=
  remaining := bits/wrapping-sub(stop, position)
  partial := bits/and(remaining, 3u64)
  tail := ((remaining != 0u64 && partial == 0u64)? | true => 4u64 | false => partial)
  middle := bits/wrapping-sub(stop, tail)
  earlier := (position < middle?
    | true => level6-write-literal-run(bytes, bitbuf, bitcount, input, position, middle, words)
    | false => {bytes: bytes, bitbuf: bitbuf, bitcount: bitcount})
  (literals, length) := (tail == 4u64?
    | true => level6-literal-quad(input, middle, words)
    | false => (tail != 0u64? | true => level6-literal-tail(input, middle, tail, words) | false => (0u64,0u64)))
  combined := bits/or(literals, bits/shift-left-wrap(code, length))
  total := bits/wrapping-add(length, width)
  out := (total <= 63u64?
    | true => level6-accumulate(earlier.bytes, earlier.bitbuf, earlier.bitcount, combined, total)
    | false => level6-join-write-separate(earlier, literals, length, code, width)).

level6-join-write-separate(earlier<path-written>, literals<u64>, length<u64>, code<u64>, width<u64>) => (out<path-written>) :=
  prefix := level6-accumulate(earlier.bytes, earlier.bitbuf, earlier.bitcount, literals, length)
  out := level6-accumulate(prefix.bytes, prefix.bitbuf, prefix.bitcount, code, width).

"""


def function(text,name):
    return re.search(rf'^{name}\([^\n]+\n.+?(?=\n\n)',text,re.M|re.S)[0]


def main():
    origin,destination=map(Path,sys.argv[1:])
    source=origin.read_text()
    helpers=[HELPER]
    for name in ('level6-write-tokens','level6-write-coded-tokens','level6-write-coded'):
        original=function(source,name)
        revised=original
        for target in ('level6-write-tokens','level6-write-coded-tokens','level6-write-coded'):
            revised=revised.replace(target+'(',target+'-joined(')
        if name!='level6-write-coded':
            begin=revised.index('  literals := ((position < match-position)?')
            end=revised.index('  length :=',begin)
            revised=revised[:begin]+revised[end:]
            old='  step := level6-accumulate(literals.bytes, literals.bitbuf, literals.bitcount, code, width)'
            assert revised.count(old)==1
            revised=revised.replace(old,'  step := level6-join-literal-match(bytes, bitbuf, bitcount, input, position, match-position, words, code, width)')
        helpers.append(revised)
    marker='level6-write-compressed(bytes<'
    assert source.count(marker)==1
    source=source.replace(marker,'\n\n'.join(helpers)+'\n\n'+marker)
    for name in ('level6-write-compressed','level6-medium-write-compressed'):
        original=function(source,name)
        revised=original.replace('level6-write-coded(','level6-write-coded-joined(')
        revised=revised.replace('level6-write-tokens(','level6-write-tokens-joined(')
        assert original!=revised
        source=source.replace(original,revised)
    destination.write_text(source)


if __name__=='__main__':
    main()
