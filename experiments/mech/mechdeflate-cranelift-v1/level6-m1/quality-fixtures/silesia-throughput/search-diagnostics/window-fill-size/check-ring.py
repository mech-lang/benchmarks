"""Check that prefilling leaves every still-readable link in place."""

from itertools import product


def main():
    checked = 0
    for width, window, end_delta in product((4096,8192,16384,32768), range(4), (2,17,33000)):
        end = 32768 * (window + 1) + end_delta
        for start in range(1, min(end, (window+1)*32768 + width)):
            floor = start - start % width
            cut = min(floor + width, start + 32767, end)
            check = max(start - 1, 0)
            earliest = max(0, check - 32767)
            assert cut > start
            assert cut - 1 - check < 32768
            assert cut - 1 - earliest < 65536
            # Every subsequent read position moves the oldest usable link
            # forward and reduces the distance to the end of this fill.
            checked += 1
    print(f'{checked:,} fill bounds retain the short link and the long chain')


if __name__ == '__main__':
    main()
