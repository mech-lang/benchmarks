"""Check exact visit budgets and distances for both packed guard forms."""

from random import Random


FLAG = (1 << 23) | (1 << 16)
STEP = 1 << 17


def compare(limit, first, budget, gaps):
    descending = ((budget + 63) << 17) | (65536 + limit - first)
    ascending = ((64 - budget) << 17) | (65535 - limit + first)
    distance = first
    for gap in gaps:
        live = distance <= limit and budget > 0
        assert ((descending & FLAG) == FLAG) == live
        assert ((ascending & FLAG) == 0) == live
        if not live:
            return
        assert limit - (descending & 32767) == distance
        assert (ascending & 65535) - (65535 - limit) == distance
        assert (descending >> 17) - 63 == budget
        assert 64 - (ascending >> 17) == budget
        descending -= STEP + gap
        ascending += STEP + gap
        distance += gap
        budget -= 1
    assert (distance <= limit and budget > 0) == ((descending & FLAG) == FLAG)
    assert (distance <= limit and budget > 0) == ((ascending & FLAG) == 0)


def main():
    count = 0
    rng = Random(6493)
    for limit in (1, 4, 32, 64, 8192, 32766, 32767):
        for dist in (1, max(1, limit - 1), limit):
            for budget in (1, 2, 17, 35, 64):
                for gap in (0, 1, limit, 32767, 65535):
                    compare(limit, dist, budget, [gap] * 65)
                    count += 1
    for _ in range(100_000):
        limit = rng.randint(1, 32767)
        distance = rng.randint(1, limit)
        max_gap = rng.choice((1, 12, 65535))
        compare(limit, distance, rng.randint(1, 64), [rng.randint(0, max_gap) for _ in range(65)])
        count += 1
    print(f'{count} search states matched the original visit and distance checks')


if __name__ == '__main__':
    main()
