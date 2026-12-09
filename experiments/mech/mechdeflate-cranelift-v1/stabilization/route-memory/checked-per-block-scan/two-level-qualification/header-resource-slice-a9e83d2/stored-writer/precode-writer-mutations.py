#!/usr/bin/env python3
"""Retain the real producer while invalidating a writer proof premise."""
from pathlib import Path
import sys

source, target = map(Path, sys.argv[1:])
text = source.read_text()
mutations = {
    'wrong-count': (
        'rest.bitcount, precode.items, precode.num-items, precode.codewords',
        'rest.bitcount, precode.items, precode.num-items + 1u64, precode.codewords',
    ),
    'wrong-item-row': (
        'rest.bitcount, precode.items, precode.num-items, precode.codewords',
        'rest.bitcount, precode.freqs, precode.num-items, precode.codewords',
    ),
    'stale-output': (
        'block-write-precode-items(step.bytes, step.bitbuf, step.bitcount, items, number, words, extra-bits, i + 1u64)',
        'block-write-precode-items(bytes, step.bitbuf, step.bitcount, items, number, words, extra-bits, i + 1u64)',
    ),
    'wrong-codeword-row': (
        'rest.bitcount, precode.items, precode.num-items, precode.codewords',
        'rest.bitcount, precode.items, precode.num-items, precode.freqs',
    ),
    'wrong-extra-shift': (
        'bits/shift-right-wrap(wide, 5u64), bits/and(count0, 255u64)',
        'bits/shift-right-wrap(wide, 4u64), bits/and(count0, 255u64)',
    ),
    'wrong-item-advance': (
        'block-write-precode-items(step.bytes, step.bitbuf, step.bitcount, items, number, words, extra-bits, i + 1u64)',
        'block-write-precode-items(step.bytes, step.bitbuf, step.bitcount, items, number, words, extra-bits, i + 2u64)',
    ),
    'stale-producer-carry': (
        'next-words, prepared.freqs, prepared.items, prepared.num-items, prepared.num-litlen-syms',
        'next-words, prepared.freqs, carried.items, prepared.num-items, prepared.num-litlen-syms',
    ),
}

target.mkdir()
for name, (before, after) in mutations.items():
    if text.count(before) != 1:
        raise ValueError(f'{name}: expected one source replacement, found {text.count(before)}')
    (target / f'{name}.mec').write_text(text.replace(before, after))
