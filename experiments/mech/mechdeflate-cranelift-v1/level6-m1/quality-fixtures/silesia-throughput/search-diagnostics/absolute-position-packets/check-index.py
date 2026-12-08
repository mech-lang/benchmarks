"""Compare packet traversal with absolute predecessor order over epoch boundaries."""

from itertools import takewhile
from random import Random
import json


WINDOW = 32768
MASK = WINDOW - 1
POSITIONS = 3 * WINDOW + 83


def ordinal(pos):
    return WINDOW + (pos & MASK)


def check(width, seed):
    mask = (1 << (width * 16)) - 1
    high = sum(0x8000 << (16 * index) for index in range(width))
    keys = Random(2041)
    expected_heads = [None] * 257
    packets = [0] * (2 * WINDOW)
    heads = [0] * len(expected_heads)
    predecessors = [None] * POSITIONS
    if seed:
        heads[0] = WINDOW
        expected_heads[0] = 0

    observed_checks = checked_candidates = 0
    for q in range(1 if seed else 0, POSITIONS):
        if q & MASK == 0:
            signs = [packet & high for packet in heads]
            heads = [packet & (sign - (sign >> 15)) for packet, sign in zip(heads, signs)]
        key = q // 911 % len(heads) if q % 5 < 2 else keys.randrange(len(heads))
        older = heads[key]
        packets[q % len(packets)] = older
        heads[key] = ((older << 16) | ordinal(q)) & mask
        predecessors[q], expected_heads[key] = expected_heads[key], q

        def originals():
            node = predecessors[q]
            while node is not None and q - node < WINDOW:
                yield q - node
                node = predecessors[node]

        def packed():
            stored = packets[q % len(packets)]
            bias = ordinal(q)
            r = width
            while r:
                delta = bias - (stored & 65535)
                if not 0 < delta < WINDOW:
                    return
                yield delta
                r -= 1
                stored >>= 16
                if r == 0:
                    prior = q - delta
                    stored = packets[prior % len(packets)]
                    bias = ordinal(q) + ((q ^ prior) & WINDOW)
                    r = width

        # Compare all visited candidates, including the end of a short chain.
        if q % 13 == 0 or q & MASK < 49:
            baseline = list(originals())
            result = list(takewhile(lambda d: d < WINDOW, packed()))
            assert result == baseline, (width, seed, q, baseline[:16], result[:16])
            observed_checks += 1
            checked_candidates += len(result)
        else:
            assert next(originals(), None) == next(packed(), None), (width, seed, q)
    return {"lanes": width, "seed": seed, "positions": POSITIONS, "full_walks": observed_checks,
            "checked_candidates": checked_candidates}


if __name__ == "__main__":
    print(json.dumps([check(width, seed) for width in (2, 4) for seed in (False, True)], indent=2))
