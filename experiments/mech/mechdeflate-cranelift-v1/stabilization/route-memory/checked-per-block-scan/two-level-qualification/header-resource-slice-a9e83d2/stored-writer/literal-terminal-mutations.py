#!/usr/bin/env python3
"""Keep the quad proof while changing its terminal or outer carry."""
from pathlib import Path
import sys

source, target = map(Path, sys.argv[1:])
text = source.read_text()
old_call = 'level6-write-tokens(bytes, bitbuf, bitcount, input, begin, end, begin, tokens, fixed, 0u64, sequence/length(tokens)))'
new_call = 'level6-stale-literal-result(bytes, bitbuf, bitcount, input, begin, end, tokens, fixed))'
helper = '''
level6-stale-literal-result(bytes<[u8]>, bitbuf<u64>, bitcount<u64>, input<[u8]>, begin<u64>, end<u64>, tokens<[u64]>, fixed<[u32]>) => (out<path-written>) :=
  stream := level6-write-tokens(bytes, bitbuf, bitcount, input, begin, end, begin, tokens, fixed, 0u64, sequence/length(tokens))
  out := {bytes: bytes, bitbuf: stream.bitbuf, bitcount: stream.bitcount}.
'''
mutations = {
    'stale-terminal-prefix': (
        'false => path-write-flush(step.bytes, step.bitbuf, step.bitcount)).',
        'false => path-write-flush(literals.bytes, step.bitbuf, step.bitcount)).',
    ),
    'stale-final-output': (
        'out := {bytes: written, bitbuf: bits/shift-right-wrap(bitbuf,',
        'out := {bytes: bytes, bitbuf: bits/shift-right-wrap(bitbuf,',
    ),
    'wrong-end-symbol': (
        'false => level6-symbol-bits(256u64, words))',
        'false => level6-symbol-bits(255u64, words))',
    ),
    'wrong-final-count': (
        'bitcount: bits/and(bitcount, 7u64)}.',
        'bitcount: bits/and(bitcount, 15u64)}.',
    ),
    'stale-outer-result': (old_call, new_call),
}

target.mkdir()
for name, (before, after) in mutations.items():
    if text.count(before) != 1:
        raise ValueError(f'{name}: expected one source replacement, found {text.count(before)}')
    changed = text.replace(before, after)
    if name == 'stale-outer-result':
        start = changed.index('\nlevel6-compress-literals(')
        changed = changed[:start] + helper + changed[start:]
    (target / f'{name}.mec').write_text(changed)
