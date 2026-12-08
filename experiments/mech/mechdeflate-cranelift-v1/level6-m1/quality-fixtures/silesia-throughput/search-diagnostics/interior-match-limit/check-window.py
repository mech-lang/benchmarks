"""Check the full-window admission and the overlapping final word."""

from random import Random


def extend_full(left, right):
    width = 4
    while True:
        offset = min(width, 250)
        a = int.from_bytes(left[offset:offset + 8], 'little')
        b = int.from_bytes(right[offset:offset + 8], 'little')
        different = a ^ b
        if different:
            first_bit = (different & -different).bit_length() - 1
            return offset + first_bit // 8
        if width > 250:
            return 258
        width += 8


def scalar(left, right):
    return next((i for i in range(4, 258) if left[i] != right[i]), 258)


def main():
    checks = 0
    for length in range(600):
        for stop in range(1, length + 1):
            complete = length >= 258 and stop <= length - 257
            assert complete == (length - (stop - 1) >= 258)
            checks += 1
    random = Random(93396)
    for mismatch in range(4, 259):
        left = random.randbytes(258)
        right = bytearray(left)
        if mismatch < 258:
            right[mismatch] ^= random.randrange(1, 256)
        assert extend_full(left, right) == scalar(left, right) == mismatch
    for distance in range(1, 258):
        prefix = random.randbytes(distance)
        periodic = (prefix * (1 + 516 // distance))[:distance + 258]
        overlap = bytearray(periodic)
        overlap[distance + random.randrange(4, 258)] ^= 1
        left = overlap[:258]
        right = overlap[distance:distance + 258]
        assert extend_full(left, right) == scalar(left, right)
    print(f"{checks} admissions, 255 first mismatches and 257 overlapping matches agree")


if __name__ == '__main__':
    main()
