"""Substitute the bounded recent-key parser and keep the same writer."""

from pathlib import Path
import sys


origin,destination = map(Path,sys.argv[1:])
source = origin.read_text()
parser = Path(__file__).with_name('medium-recent-parser.mec').read_text()
begin=source.index('// One contiguous input below 10,000 bytes')
end=source.index('// The two 32-bit price lanes',begin)
base=source[:begin]+parser
tail=source[end:].replace('[u16]:1,75856','[u64]:1,12608').replace('75537u64','12289u64')
for symbol in ('heads[slot]','heads[bits/wrapping-add(slot, 1u64)]','heads[bits/wrapping-add(slot, 2u64)]','heads[bits/wrapping-add(slot, 3u64)]'):
    old=f'bt-word16({symbol})'
    assert tail.count(old)==1
    tail=tail.replace(old,symbol)
old = '''  initial := level6-medium-empty-history()
  history := level6-medium-increment(initial, 256u64)
  minimum := level6-initial-minimum(input, 0u64, length)
  tokens := sequence/with-capacity(0u64, length / 4u64)
  parsed := level6-medium-parse(history, input, tokens, 0u64, length, minimum)'''
new = '''  initial := level6-recent-empty-history()
  history := level6-recent-increment(initial, 256u64)
  tokens := sequence/with-capacity(0u64, length / 4u64)
  parsed := level6-recent-parse-stream(history, input, tokens, 0u64, length)'''
assert tail.count(old)==1
destination.write_text(base+tail.replace(old,new))
