"""Test the packed result predicates over both search budgets."""

from itertools import product


def main():
    candidates = [(0, 0)]
    candidates.extend(product(range(1, 36), range(32768)))
    for remaining, distance in candidates:
        word = (remaining << 16) | distance
        assert (word != 0) == (remaining != 0)
        assert (word >= 2 << 16) == (remaining > 1)
    print(f'{len(candidates):,} packed results preserve both decisions')


if __name__ == '__main__':
    main()
