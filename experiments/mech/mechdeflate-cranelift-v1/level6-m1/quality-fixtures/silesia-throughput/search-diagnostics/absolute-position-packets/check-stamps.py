"""Check lazy bucket rebasing through two sixteen-bit stamp wraps."""

from itertools import takewhile
from random import Random
import json


WINDOW = 1 << 15
PERIOD = 1 << 16
MASK = (1 << 48) - 1
SIGN = 0x800080008000
SAMPLE_KEYS = 271


def check():
    heads = [0] * SAMPLE_KEYS
    history = [[] for _ in heads]
    packets = {}
    rng = Random(3698)
    checks = 0
    for epoch in range(2 * PERIOD + 3):
        stamp = epoch % PERIOD
        if epoch and stamp % (PERIOD // 2) == 0:
            last = (stamp - 1) % PERIOD
            heads = [value if value >> 48 == last else 0 for value in heads]
        offsets = (0, 17, 911, 16383, 30001, 32767)
        for slot, offset in enumerate(offsets):
            q = epoch * WINDOW + offset
            # Two sparsely used buckets exercise old tags at wrap and half-wrap.
            if slot == 0 and epoch % PERIOD == 0:
                key = 0
            elif slot == 1 and epoch % PERIOD >= PERIOD - 2:
                key = 1
            elif slot == 2 and epoch % PERIOD == 0:
                key = 1
            elif slot >= 4:
                key = 2 + (epoch % 2)
            else:
                key = rng.randrange(4, len(heads))
            current = heads[key]
            age = (stamp - (current >> 48)) % PERIOD
            previous = current & MASK
            if age == 1:
                sign = previous & SIGN
                previous &= sign - (sign >> 15)
            elif age != 0:
                previous = 0
            packets[q] = previous
            heads[key] = (stamp << 48) | (((previous << 16) | (WINDOW + offset)) & MASK)
            live = takewhile(lambda prior: q - prior < WINDOW, reversed(history[key]))
            expected = [q - prior for prior in live]
            observed = []
            packet = packets[q]
            bias = WINDOW + offset
            lanes = 3
            while True:
                d = bias - (packet & 65535)
                if not 0 < d < WINDOW:
                    break
                assert not observed or d > observed[-1], (epoch, slot, observed, d)
                observed.append(d)
                lanes -= 1
                if lanes:
                    packet >>= 16
                else:
                    prior = q - d
                    packet = packets[prior]
                    bias = WINDOW + offset + ((q ^ prior) & WINDOW)
                    lanes = 3
            assert observed == expected, (epoch, slot, observed, expected)
            history[key].append(q)
            checks += 1
    return {"epochs": 2 * PERIOD + 3, "wraps": 2, "checked_searches": checks}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
