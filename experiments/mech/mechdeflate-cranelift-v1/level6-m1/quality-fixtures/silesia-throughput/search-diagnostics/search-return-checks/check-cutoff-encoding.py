"""Check the emitted cutoff predicates at unsigned comparison boundaries."""

from argparse import ArgumentParser
from itertools import product
import json
from pathlib import Path
from struct import unpack_from


def compare(left, right):
    """Encode the two NZCV bits consumed by these conditions."""
    return (int(left == right) << 2) | (int(left >= right) << 1)


def holds(condition, flags):
    carry, zero = bool(flags & 2), bool(flags & 4)
    if condition == 2:  # HS
        return carry
    if condition == 3:  # LO
        return not carry
    if condition == 9:  # LS
        return not carry or zero
    raise AssertionError(f"Unexpected condition {condition}")


def conditional_compare(word, registers, flags):
    assert word & 0xFFE00410 == 0xFA400000
    cond = (word >> 12) & 15
    if not holds(cond, flags):
        return word & 15
    left = registers[(word >> 5) & 31]
    right = (word >> 16) & 31
    if not word & 0x800:
        right = registers[right]
    return compare(left, right)


def check(region, start, length_register, visit_register):
    setup, bound, len_check, remaining, _, branch = unpack_from("<6I", region, start)
    assert setup & 0xFFE0001F == 0xD2800017  # MOV X23, immediate
    limit = (setup >> 5) & 0xFFFF
    assert bound == 0xEB00037F               # CMP X27, X0
    assert branch & 0xFF00001F == 0x54000009  # B.LS
    assert len_check >> 5 & 31 == length_register
    assert remaining >> 5 & 31 == visit_register
    values = [0, 1, 2, 3, 63, 64, 65, 66, 258, 32767, 32768, 0xFFFFFFFF, 0xFFFFFFFFFFFFFFFF]
    cases = 0
    for cutoff, node, length, visits in product(values, repeat=4):
        registers = {0: cutoff, 27: node, 23: limit, length_register: length, visit_register: visits}
        flags = compare(registers[27], registers[0])
        flags = conditional_compare(len_check, registers, flags)
        flags = conditional_compare(remaining, registers, flags)
        assert holds(branch & 15, flags) == (node < cutoff or length >= 65 or visits <= 1)
        cases += 1
    return cases


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("parser_region", type=Path)
    args = parser.parse_args()
    code = args.parser_region.read_bytes()
    counts = {address: check(code, address, length, visits)
              for address, length, visits in ((13392, 25, 1), (13644, 5, 1), (18308, 3, 2), (18564, 5, 2))}
    print(json.dumps({"unsigned_cutoff_cases_by_offset": counts, "cases": sum(counts.values())}, indent=2))


if __name__ == "__main__":
    main()
