"""Check the two hash-head layouts against the original tables."""

from random import Random

MULTIPLIER = 506832829
SEED = 32768
HIGH = 0x8000800080008000


def layout3(hash3):
    group = hash3 & 127
    column = hash3 >> 7
    return group * 768 + column * 3, group * 256 + column


def layout4(hash4):
    group = (hash4 >> 1) & 127
    column = hash4 >> 8
    bit = hash4 & 1
    return group * 768 + column * 3 + 1 + bit, group * 256 + column, 16 << bit


def lane(word, shift):
    return (word >> shift) & 65535


def update(word, shift, value):
    return (word & ~(65535 << shift)) | (value << shift)


def rebase(value):
    return max(0, value - SEED)


def rebase_word(word):
    marks = word & HIGH
    return word & (marks - (marks >> 15))


def main():
    random = Random(240951)
    short_slots = [layout3(h) for h in range(32768)]
    long_slots = [layout4(h) for h in range(65536)]
    assert set(slot[0] for slot in short_slots + long_slots) == set(range(98304))
    word_fields = {(slot, 0) for _, slot in short_slots} | {(slot, shift) for _, slot, shift in long_slots}
    assert word_fields == {(slot, shift) for slot in range(32768) for shift in (0, 16, 32)}

    short = [0] * 32768
    long = [0] * 65536
    interleaved = [0] * 98304
    packed = [0] * 32768
    short[0] = long[0] = interleaved[0] = interleaved[1] = SEED
    packed[0] = SEED | SEED << 16
    seeds = [random.getrandbits(24) for _ in range(256)]
    same = 0
    for position in range(1, 4 * SEED):
        if position % SEED == 0:
            short = list(map(rebase, short))
            long = list(map(rebase, long))
            interleaved = list(map(rebase, interleaved))
            packed = list(map(rebase_word, packed))
        prefix = random.choice(seeds) if position % 3 else random.getrandbits(24)
        fourth = random.getrandbits(8) if position % 2 else 0
        key = prefix | fourth << 24
        hash3 = (prefix * MULTIPLIER >> 17) & 32767
        hash4 = (key * MULTIPLIER >> 16) & 65535
        assert hash3 & 127 == (hash4 >> 1) & 127
        short_column = ((hash4 >> 8) - fourth * (MULTIPLIER & 255)) & 255
        assert hash3 == (short_column << 7) | ((hash4 >> 1) & 127)
        inter3, word3 = short_slots[hash3]
        inter4, word4, shift = long_slots[hash4]
        assert (word3 == word4) == (fourth == 0)
        assert short[hash3] == interleaved[inter3] == lane(packed[word3], 0)
        assert long[hash4] == interleaved[inter4] == lane(packed[word4], shift)
        ordinal = SEED + position % SEED
        short[hash3] = long[hash4] = interleaved[inter3] = interleaved[inter4] = ordinal
        word = update(packed[word4], shift, ordinal)
        if word3 == word4:
            same += 1
            packed[word4] = update(word, 0, ordinal)
        else:
            packed[word3] = update(packed[word3], 0, ordinal)
            packed[word4] = word
    assert same > 0
    print(f"{4 * SEED - 1} insertions and three rebases agree for both layouts")


if __name__ == '__main__':
    main()
