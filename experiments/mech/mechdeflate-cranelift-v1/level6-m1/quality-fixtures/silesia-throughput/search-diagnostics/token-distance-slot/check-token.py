"""Check slot equivalence and packed widths over all DEFLATE distances."""

from pathlib import Path
import re


def arithmetic_slot(distance):
    offset = distance - 1
    if distance <= 4:
        return offset
    high = offset.bit_length() - 1
    return 2 * high + ((offset >> (high - 1)) & 1)


def main():
    library = Path(__file__).resolve().parents[3] / 'compiler/libraries/mechdeflate/mechdeflate.mec'
    match = re.search(r'^deflate-table-offset-slots := \[([^]]+)\]', library.read_text(), re.M)
    table = [int(entry.removesuffix('u8')) for entry in match[1].split()]
    packed_checks = 0
    for distance in range(1, 32769):
        amount = ((256 - distance) & 0xFFFFFFFF) >> 29
        index = (distance - 1) >> amount
        expected = (table[index] if index < len(table) else 0) + 2 * amount
        slot = arithmetic_slot(distance)
        assert 0 <= slot <= 29 and slot == expected
        for at in (0, 300000, (1 << 32)-1):
            for length in (3, 258):
                word = (slot << 57) | (at << 25) | (distance << 9) | length
                assert word >> 57 == slot
                assert ((word >> 25) & 0xFFFFFFFF) == at
                assert ((word >> 9) & 0xFFFF) == distance
                assert word & 511 == length
                packed_checks += 1
    print(f'32,768 distances match the table and {packed_checks:,} packed tokens round-trip')


if __name__ == '__main__':
    main()
