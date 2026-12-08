"""Check visit counts and first-match order at suffix and history boundaries."""

from itertools import product
from random import Random


def reference(distance, attempts, suffix, entries):
    while distance < 32768 and distance <= suffix:
        gap, match = entries[distance]
        if match == 2:
            return distance, attempts
        if attempts <= 1:
            break
        distance += gap
        attempts -= 1
    return None


def paired(distance, attempts, suffix, entries):
    limit = min(32767, suffix)
    while distance <= limit:
        gap, first_match = entries[distance]
        second = distance + gap
        if attempts <= 1 or second > limit:
            return (distance, attempts) if first_match == 2 else None
        next_gap, second_match = entries[second]
        if first_match == 2:
            return distance, attempts
        if second_match == 2:
            return second, attempts - 1
        if attempts <= 2:
            break
        distance = second + next_gap
        attempts -= 2
    return None


def check(start, attempts, suffix, entries):
    expected = reference(start, attempts, suffix, entries)
    actual = paired(start, attempts, suffix, entries)
    assert expected == actual, (start, attempts, suffix, expected, actual)


count = 0
for size in range(1, 7):
    for matches in product(range(3), repeat=size):
        for start in (1, 32769 - size):
            nodes = list(range(start, start + size))
            entries = {node: (1 if index + 1 < size else 32768, match)
                       for index, (node, match) in enumerate(zip(nodes, matches))}
            for suffix in (start - 1, *nodes, 65535):
                for attempts in range(1, size + 2):
                    check(start, attempts, suffix, entries)
                    count += 1

random = Random(123)
for _ in range(100_000):
    start = random.randint(1, 32769)
    distance = start
    entries = {}
    for _ in range(35):
        gap = random.randrange(0, 1800)
        entries[distance] = (gap, random.randrange(11) // 5)
        if gap == 0:
            break
        distance += gap
    check(start, random.choice((1, 2, 17, 35)), random.randrange(65536), entries)
    count += 1

print(f'{count} matched reference walks')
