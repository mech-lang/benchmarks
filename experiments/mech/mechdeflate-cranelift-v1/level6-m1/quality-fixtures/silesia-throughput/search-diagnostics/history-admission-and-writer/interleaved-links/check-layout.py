"""Check paired gaps and floor-three admission across history refills."""

from array import array
from collections import Counter
import json
from random import Random


WINDOW = 32768
FILL = WINDOW // 2
LONG = 2 * WINDOW
MULTIPLIER = 506832829


def check(source, seeded):
    heads4 = array("H", [0]) * LONG
    heads3 = array("H", [0]) * WINDOW
    long_links = array("H", [0]) * LONG
    short_links = array("H", [0]) * WINDOW
    paired = array("I", [0]) * LONG
    start = int(seeded)
    if seeded:
        heads4[0] = WINDOW
        heads3[0] = WINDOW
    end = len(source) - 4
    result = Counter()
    while start < end:
        if start % WINDOW == 0:
            heads4 = array("H", (max(0, v - WINDOW) for v in heads4))
            heads3 = array("H", (max(0, v - WINDOW) for v in heads3))
        through = min(end, (start // FILL + 1) * FILL)
        for position in range(start, through):
            key = int.from_bytes(source[position:position + 4], "little")
            hash4 = ((key * MULTIPLIER) >> 16) & (LONG - 1)
            hash3 = ((((key & 0xFFFFFF) * MULTIPLIER) >> 17) & (WINDOW - 1))
            recent = WINDOW + (position & (WINDOW - 1))
            gap4, gap3 = recent - heads4[hash4], recent - heads3[hash3]
            heads4[hash4], heads3[hash3] = recent, recent
            slot = position & (LONG - 1)
            long_links[slot] = gap4
            short_links[position & (WINDOW - 1)] = gap3
            paired[slot] = gap4 | (gap3 << 16)
        # The newest half-window contains every current-position probe
        # in this fill. Earlier visits use only the long halfword.
        for position in range(max(int(seeded), through - WINDOW), through):
            entry = paired[position & (LONG - 1)]
            assert entry >> 16 == short_links[position & (WINDOW - 1)]
            result["short_reads"] += 1
        for position in range(max(int(seeded), through - WINDOW - FILL), through):
            assert paired[position & (LONG - 1)] & (LONG - 1) == long_links[position & (LONG - 1)]
            result["long_reads"] += 1
        for position in range(max(start, WINDOW), through):
            gap = long_links[position & (LONG - 1)]
            short = short_links[position & (WINDOW - 1)]
            if short < WINDOW or gap >= WINDOW:
                continue
            # With a floor of three, an extra long search after a stale
            # short head must fail its four-byte comparison on every visit.
            result["extra_long_searches"] += 1
            prefix = source[position:position + 4]
            for _ in range(35):
                candidate = position - gap
                assert 0 <= candidate < position
                assert source[candidate:candidate + 4] != prefix
                result["rejected_candidates"] += 1
                gap += long_links[candidate & (LONG - 1)]
                if gap >= WINDOW:
                    break
        result["fills"] += 1
        start = through
    return result


def main():
    rng = Random(4021)
    random = rng.randbytes(4 * WINDOW + 271)
    tandem = b"mech-early-and-ordered-gap-data" * 1024
    shaped = ((tandem + rng.randbytes(16013) + bytes(6999)) * 3)[:len(random)]
    results = {name: {str(seed): check(data, seed) for seed in (False, True)}
               for name, data in (("random", random), ("tandem_and_random", shaped))}
    assert all(counts["extra_long_searches"] > 0 for per_seed in results.values() for counts in per_seed.values())
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
