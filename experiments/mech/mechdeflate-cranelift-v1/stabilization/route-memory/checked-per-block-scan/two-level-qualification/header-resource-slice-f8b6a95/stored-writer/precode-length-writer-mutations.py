#!/usr/bin/env python3
"""Alter the writer while keeping the packed precode producer unchanged."""
from pathlib import Path
import sys

source, target = map(Path, sys.argv[1:])
text = source.read_text()
start = text.index('\nblock-write-precode-lens(')
end = text.index('\nblock-write-precode-item(', start)
setup = 'block-write-precode-lens(precode.codewords, permutation, precode.num-explicit-lens, 1u64, first.bitbuf, first.bitcount)'
mutations = {
    'wrong-trim-count': (setup, setup.replace('precode.num-explicit-lens', 'precode.num-litlen-syms'), False),
    'wrong-permutation': (setup, setup.replace('permutation,', 'extra-bits,'), False),
    'wrong-codeword-row': (setup, setup.replace('precode.codewords', 'precode.freqs'), False),
    'wrong-start-index': (setup, setup.replace('1u64', '0u64'), False),
    'wrong-packed-shift': ('bits/and(bitcount, 255u64)', 'bits/and(bitcount, 253u64)', True),
    'wrong-count-step': ('bitcount + 3u64', 'bitcount + 4u64', True),
    'stale-bitbuffer': ('false => (bitbuf, bitcount)', 'false => (0u64, bitcount)', True),
    'stale-prefix': ('rest := path-write-flush(first.bytes, buf6, count6)', 'rest := path-write-flush(bytes, buf6, count6)', False),
}

target.mkdir()
for name, (before, after, only_body) in mutations.items():
    body = text[start:end] if only_body else text
    if body.count(before) != 1:
        raise ValueError(f'{name}: expected one source replacement, found {body.count(before)}')
    result = body.replace(before, after)
    if only_body:
        result = text[:start] + result + text[end:]
    (target / f'{name}.mec').write_text(result)
