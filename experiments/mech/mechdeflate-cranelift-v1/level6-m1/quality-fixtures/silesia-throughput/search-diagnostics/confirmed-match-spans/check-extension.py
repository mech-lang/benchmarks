"""Check preserved match choices when a prefix and suffix are proven equal."""
from itertools import product

def extension(left, right, start, maximum):
    return next((at for at in range(start, maximum) if left[at] != right[at]), maximum)

def candidate(left, right, best, maximum, check_gap):
    overlap = 4 <= best <= 7
    gap = check_gap and 8 <= best <= 15 and maximum >= 12
    if gap:
        difference = int.from_bytes(left[4:12], 'little') ^ int.from_bytes(right[4:12], 'little')
        if difference & ((1 << ((best - 7) * 8)) - 1):
            return best
    start = best + 1 if overlap or gap else 4
    return extension(left, right, start, maximum)

left = bytes(range(256)) + b'\x01\x02'
checked = 0
for maximum, best, mismatch in product(range(5, 259), range(2, 17), range(4, 259)):
    if best >= maximum or (best >= 4 and best - 3 <= mismatch <= best):
        continue
    right = bytearray(left)
    if mismatch < 258:
        right[mismatch] ^= 1
    expected = min(mismatch, maximum)
    for check_gap in (False, True):
        result = candidate(left, right, best, maximum, check_gap)
        assert (max(best, result), result > best) == (max(best, expected), expected > best)
    checked += 1
print(f'{checked:,} admitted cases agree for both variants')
