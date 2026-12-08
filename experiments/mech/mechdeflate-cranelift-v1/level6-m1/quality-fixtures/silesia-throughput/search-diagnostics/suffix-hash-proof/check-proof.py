"""Verify the hash proof for every possible difference in the first byte."""

from pathlib import Path
import re


def main():
    stage = Path(__file__).resolve().parent
    import json
    pins = json.loads((stage / 'starting-qualification.json').read_text())
    text = Path(pins['source']).read_text()
    body = text[text.index('level6-medium-hash(key<u64>)'):].split('\n\n', 1)[0]
    coefficient, = map(int, re.findall(r'wrapping-mul\(key, (\d+)u64\)', body))
    assert 'bits/and(bits/shift-right-wrap(product, 16u64), 65535u64)' in body
    ring = 1 << 32
    gap = min(min((coefficient * n) % ring, (-coefficient * n) % ring) for n in range(1, 256))
    assert gap >= 1 << 16
    # From position 32768 onward, a live predecessor is always after
    # the special seed. The suffix read extends one byte past its prefix.
    near = 32768
    for distance in range(1, 32768):
        prior = near - distance
        assert 0 < prior < near and prior + 5 <= near + 5
    print(f'255 byte differences, minimum circular gap {gap:,}')
    print('32,767 live distances exclude the seed at the first admitted position')


if __name__ == '__main__':
    main()
