"""Compare the distance and descending window walks at boundary positions."""

from random import Random

WINDOW = 32768
WORD = (1 << 64) - 1
NONE = (0, 0)


def original(data, links, position, suffix, first, attempts):
    distance = first or WINDOW
    while distance < WINDOW and distance <= suffix:
        prior = (position - distance) & WORD
        gap = links.get(prior, WINDOW)
        if (data[suffix - distance:suffix - distance + 4] == data[suffix:suffix + 4]
                and data[prior:prior + 4] == data[position:position + 4]):
            return distance, attempts
        if attempts <= 1:
            return NONE
        distance += gap
        attempts -= 1
    return NONE


def descending(data, links, position, suffix, first, attempts, nearest):
    limit = min(WINDOW - 1, suffix)
    if nearest > limit:
        return NONE
    rank = (limit - (first or WINDOW)) & WORD
    prior_base = (position - limit) & WORD
    suffix_base = suffix - limit
    while rank <= limit:
        prior = (prior_base + rank) & WORD
        gap = links.get(prior, WINDOW)
        if rank <= limit - nearest:
            at = suffix_base + rank
            assert at + 4 <= len(data)
            if (data[at:at + 4] == data[suffix:suffix + 4]
                    and data[prior:prior + 4] == data[position:position + 4]):
                return limit - rank, attempts
        if attempts <= 1 or gap == 0:
            return NONE
        rank = (rank - gap) & WORD
        attempts -= 1
    return NONE


def prepare(data):
    heads = {0: 0}
    links = {0: 0}
    for i in range(1, len(data) - 3):
        # Collisions keep candidates that still require an exact byte comparison.
        bucket = (int.from_bytes(data[i:i + 4], "little") * 2654435761 >> 24) & 511
        predecessor = heads.get(bucket)
        if predecessor is None:
            links[i] = WINDOW
        else:
            links[i] = min(WINDOW, i - predecessor)
        heads[bucket] = i
    return links


rng = Random(190721)
checks = 0
matches = 0
truncated = 0
for period in (1, 2, 3, 7, 18, 32, 49, 82, 113, 175):
    pattern = rng.randbytes(period)
    data = bytearray((pattern * (66700 // period + 1))[:66700])
    for _ in range(3000):
        at = rng.randrange(len(data))
        data[at] = rng.randrange(256)
    links = prepare(data)
    positions = [1, 2, 3, 4, 8, 16, 4095, 4096, 32766, 32767, 32768, 32769, 65535, 65536]
    positions.extend(rng.randrange(1, 66440) for _ in range(4000))
    for position in positions:
        suffix = position + rng.randrange(1, 251)
        first = links[position]
        for budget in (1, 2, 17, 35):
            ref = original(data, links, position, suffix, first, budget)
            assert descending(data, links, position, suffix, first, budget, 0) == ref
            nearest = links[suffix]
            assert descending(data, links, position, suffix, first, budget, nearest) == ref
            checks += 1
            matches += ref != NONE
            truncated += 0 < nearest < WINDOW and nearest > first

# Check exhausted windows, expired gaps, and zero gaps with both matching
# and nonmatching bytes. These cases also cover distances before input zero.
data = b"ababbaab" * 4099
for position in (0, 1, 4, 7, 31, 32764, 32767, 32768):
    suffix = position + 1
    for first in (0, 1, 2, 3, 4, 5, 19, 32766, 32767, 32768, 65535):
        for gap in (0, 1, 2, 13, 32766, 32767, 32768, 65535):
            links = {(position - first) & WORD: gap}
            for budget in (0, 1, 2, 17, 35):
                ref = original(data, links, position, suffix, first, budget)
                assert descending(data, links, position, suffix, first, budget, 0) == ref
                checks += 1
                matches += ref != NONE

print(f"Checked {checks} walks, including {matches} matches and {truncated} nearer-prefix cutoffs.")
