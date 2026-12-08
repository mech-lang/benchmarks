"""Compare split arithmetic for bounded, conserving frequency snapshots."""

from random import Random


def bins(frequencies):
    literals = [
        sum(frequencies[block + side : block + 64 : 2])
        for block in range(0, 256, 64)
        for side in (0, 1)
    ]
    return literals + [sum(frequencies[257:263]), sum(frequencies[263:286])]


def frequencies(random, literal_count, matches):
    result = [0] * 286
    result[256] = 1
    for start, count, width in ((0, literal_count, 256), (257, matches, 29)):
        for _ in range(7):
            increment = random.randrange(count + 1)
            result[start + random.randrange(width)] += increment
            count -= increment
        result[start + random.randrange(width)] += count
    return result


def compare(before, after):
    old, new = bins(before), bins(after)
    count, old_count = sum(new), sum(old)
    matches = sum(after[257:286])
    assert 0 <= matches <= 50000 and count <= 305257
    assert count - matches == sum(after[:256])
    assert matches - new[8] == new[9]

    original = sum(abs((b - a) * old_count - a * (count - old_count))
                   for a, b in zip(old, new, strict=True))
    collapsed = 2 * sum(max(0, b * old_count - a * count)
                        for a, b in zip(old, new, strict=True))
    assert original == collapsed


def main():
    random = Random(95873)
    examples = [(0, 0, 305257, 0), (0, 0, 255257, 50000), (0, 50000, 255257, 0),
                (17, 31, 392, 120), (0, 0, 0, 0), (305257, 0, 0, 0)]
    for _ in range(16384):
        matches = random.randrange(50001)
        literals = random.randrange(305258 - matches)
        capacity = 305257 - matches - literals
        more_matches = random.randrange(min(50000 - matches, capacity) + 1)
        more_literals = random.randrange(capacity - more_matches + 1)
        examples.append((literals, matches, more_literals, more_matches))

    for literals, matches, more_literals, more_matches in examples:
        before = frequencies(random, literals, matches)
        increment = frequencies(random, more_literals, more_matches)
        after = [a + b for a, b in zip(before, increment, strict=True)]
        after[256] = 1
        compare(before, after)
    print(f"{len(examples)} frequency snapshots preserved the counts and split delta")


if __name__ == '__main__':
    main()
