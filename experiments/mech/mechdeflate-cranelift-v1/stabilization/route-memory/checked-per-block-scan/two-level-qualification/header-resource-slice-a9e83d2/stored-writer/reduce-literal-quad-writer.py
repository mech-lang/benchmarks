#!/usr/bin/env python3
"""Retain the clipped literal caller, both row writers and the token terminal."""
from pathlib import Path
import runpy
import sys

checkout, output = map(Path, sys.argv[1:])
library = checkout / 'libraries/mechdeflate'
assembler = runpy.run_path(str(library / 'assemble-level6.py'))
level6 = assembler['definitions']((library / 'level6.mec').read_bytes())
start = level6[b'level6-compress-literals']
old = b'''  frequencies := optimal-count-packed-literals(input, begin, end - begin)
  last := end == length
  flag := (last? | true => 1u64 | false => 0u64)
  step := level6-flush-adaptive(bytes, bitbuf, bitcount, input, begin, end, tokens, frequencies, fixed, flag)
'''
new = b'''  last := end == length
  flag := (last? | true => 1u64 | false => 0u64)
  step := ((end - begin < 4u64)?
    | true => block-store-at(bytes, bitbuf, bitcount, input, begin, end, flag)
    | false => level6-write-tokens(bytes, bitbuf, bitcount, input, begin, end, begin, tokens, fixed, 0u64, sequence/length(tokens)))
'''
if start.count(old) != 1:
    raise ValueError('The frozen literal block caller changed')
level6[b'level6-compress-literals'] = start.replace(old, new)
entry = b'''literal-quad-writer-frontier(input<[u8]>, output<[u8]>) => (out<[u8]>) :=
  length := sequence/length(input)
  bytes := sequence/reserve(output, deflate-compress-bound(length))
  fixed := sequence/reserve(deflate-fixed-main-codewords, 0u64)
  tokens := sequence/with-capacity(0u64, 0u64)
  written := level6-compress-literals(input, bytes, 0u64, 0u64, tokens, fixed, 0u64, length)
  out := written.bytes.

literal-quad-writer-frontier(input<[u8]>, output<[u8]>)
'''
needed = set()
pending = assembler['referenced_names'](entry)
while pending:
    name = pending.pop()
    if name in level6 and name not in needed:
        needed.add(name)
        pending.extend(assembler['referenced_names'](level6[name]))
fragment = b'\n'.join(level6[name] for name in level6 if name in needed) + b'\n' + entry
output.write_bytes(assembler['assemble']((library / 'mechdeflate.mec').read_bytes(), fragment))
