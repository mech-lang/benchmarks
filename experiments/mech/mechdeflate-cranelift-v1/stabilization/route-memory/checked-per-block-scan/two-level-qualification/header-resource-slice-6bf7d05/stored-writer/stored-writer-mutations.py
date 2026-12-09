#!/usr/bin/env python3
"""Write negative variants of the reduced stored writer for the proof probe."""
from pathlib import Path
import sys

source, target = map(Path, sys.argv[1:])
text = source.read_text()
mutations = {
    'payload-from-zero': (
        'sequence/append-sublist(header3, input, in-next, length)',
        'sequence/append-sublist(header3, input, 0u64, length)',
    ),
    'payload-overrun': (
        'sequence/append-sublist(header3, input, in-next, length)',
        'sequence/append-sublist(header3, input, in-next, length + 1u64)',
    ),
    'stale-row': (
        'sequence/append-sublist(header3, input, in-next, length)',
        'sequence/append-sublist(header2, input, in-next, length)',
    ),
    'wrong-nlen': (
        'sequence/append-le-bytes(header2, bits/not(length), 2u8)',
        'sequence/append-le-bytes(header2, length, 2u8)',
    ),
    'wrong-header-width': (
        'sequence/append-le-bytes(header2, bits/not(length), 2u8)',
        'sequence/append-le-bytes(header2, bits/not(length), 3u8)',
    ),
    'wrong-pad': (
        'sequence/append(header0, 0u8) | false => header0)',
        'sequence/append(header0, 1u8) | false => header0)',
    ),
    'wrong-input': (
        'stored-writer-frontier(input<[u8]>, output<[u8]>) => (out<[u8]>) :=\n  length := sequence/length(input)',
        'stored-writer-frontier(input<[u8]>, output<[u8]>) => (out<[u8]>) :=\n  length := sequence/length(output)',
    ),
    'wrong-limit': (
        'limit := begin + bt-minimum(length - begin, 65535u64)',
        'limit := begin + bt-minimum(length - begin, 65536u64)',
    ),
    'wrong-continuation': (
        'level6-compress-literals(input, step.bytes, step.bitbuf, step.bitcount, end, length))',
        'level6-compress-literals(input, step.bytes, step.bitbuf, step.bitcount, begin, length))',
    ),
    'wrong-return': (
        'true => {bytes: payload, bitbuf: 0u64, bitcount: 0u64} | false => block-store-at',
        'true => {bytes: header3, bitbuf: 0u64, bitcount: 0u64} | false => block-store-at',
    ),
    'wrong-parent-return': (
        'level6-compress-literals(input, step.bytes, step.bitbuf, step.bitcount, end, length))',
        'level6-compress-literals(input, bytes, step.bitbuf, step.bitcount, end, length))',
    ),
}

target.mkdir(parents=True, exist_ok=True)
for name, (before, after) in mutations.items():
    if text.count(before) != 1:
        raise RuntimeError(f'{name}: {text.count(before)} matching values')
    (target / f'{name}.mec').write_text(text.replace(before, after))
