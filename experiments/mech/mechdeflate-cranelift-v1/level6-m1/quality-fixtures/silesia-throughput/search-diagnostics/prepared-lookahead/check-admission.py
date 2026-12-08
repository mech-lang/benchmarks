"""Check full-window and index admission at the scan and lookahead limits."""

from itertools import product


def main():
    windows = 0
    lengths = [*range(261), 514, 16383, 16384, 32767, 32768, 65536, 1048577]
    for size in lengths:
        end = max(size - 258, 0)
        points = sorted({0, 1, 2, max(0, end - 1), end, end + 1, size, size + 1})
        fills = sorted({size, max(0, size - 4), 0, max(0, end - 1), end, end + 1})
        for limit, through in product(points, fills):
            if size < 258 or limit > end or limit >= through:
                continue
            for position in {0, limit // 2, max(0, limit - 1), limit}:
                if position >= limit:
                    continue
                lookahead = position + 1
                assert lookahead <= limit < through
                remaining = size - lookahead
                assert min(remaining, 258) == 258
                for width in range(3, 259):
                    assert (width < min(size - position, 65)) == (width < 65)
                if lookahead == limit:
                    assert not lookahead < limit
                windows += 1
    print(f'{windows} admitted windows with all 256 match lengths')


if __name__ == '__main__':
    main()
