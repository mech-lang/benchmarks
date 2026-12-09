#!/usr/bin/env python3
"""Distinguish the clipped literal writer's span, reads and current output."""
from pathlib import Path
import sys

source, target = map(Path, sys.argv[1:])
text = source.read_text()
begin = text.index('\nlevel6-write-literal-run(')
end = text.index('\nlevel6-match-bits(', begin)
body = text[begin:end]
mutations = {
    'stale-row': ('level6-write-literal-run(step.bytes, step.bitbuf, step.bitcount, input, next, end, words)', 'level6-write-literal-run(bytes, step.bitbuf, step.bitcount, input, next, end, words)', True),
    'wrong-stride': ('next := bits/wrapping-add(position, 4u64)', 'next := bits/wrapping-add(position, 3u64)', True),
    'continue-at-end': ('quad && (next < end)', 'quad && (next <= end)', True),
    'stale-return-row': ('false => step).', 'false => {bytes: bytes, bitbuf: step.bitbuf, bitcount: step.bitcount}).', True),
    'unguarded-partial-read': ('second := (count >= 2u64)', 'second := (count >= 1u64)', False),
    'wrong-full-read-start': ('packed<u64> := prefix-readable(input, position)', 'packed<u64> := prefix-readable(input, position + 1u64)', False),
    'wrong-codebook-size': ('sequence/reserve(deflate-fixed-main-codewords, 0u64)', 'sequence/reserve([0u32], 0u64)', False),
    'wrong-terminal-prefix': ('level6-accumulate(literals.bytes, literals.bitbuf, literals.bitcount, code, width)', 'level6-accumulate(bytes, literals.bitbuf, literals.bitcount, code, width)', False),
    'nonempty-tokens': ('tokens := sequence/with-capacity(0u64, 0u64)', 'tokens := sequence/append(sequence/with-capacity(0u64, 0u64), 0u64)', False),
}

target.mkdir()
for name, (before, after, only_body) in mutations.items():
    fragment = body if only_body else text
    if fragment.count(before) != 1:
        raise ValueError(f'{name}: expected one source replacement, found {fragment.count(before)}')
    result = fragment.replace(before, after)
    if only_body:
        result = text[:begin] + result + text[end:]
    (target / f'{name}.mec').write_text(result)
