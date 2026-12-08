"""Use the prefix and ending words already checked by the reference parser."""

from pathlib import Path
import sys


origin,destination=map(Path,sys.argv[1:3])
source=origin.read_text()
before='  length := ((remaining != 0u64)? | true => extend-length(input, position, prior, 4u64, maximum) | false => best)'
after='''  known := (tail-at <= 4u64? | true => tail-at + 4u64 | false => 4u64)
  length := ((remaining != 0u64)? | true => extend-length(input, position, prior, known, maximum) | false => best)'''
assert source.count(before)==1
source=source.replace(before,after)
if len(sys.argv)==4 and sys.argv[3]=='--checked-selector':
    old='''  available := sequence/length(input)
  out := ((at <= available - 4u64)? | true => prefix-readable(input, at) == key | false => false).'''
    new='''  out := prefix-readable(input, at) == key.'''
    assert source.count(old)==1
    source=source.replace(old,new)
destination.write_text(source)
