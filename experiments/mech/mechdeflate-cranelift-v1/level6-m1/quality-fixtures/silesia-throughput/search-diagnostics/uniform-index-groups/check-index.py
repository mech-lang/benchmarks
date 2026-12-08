"""Prove group equivalence at complete four-position spans."""
from random import Random

def indices(word):
    product4 = (word & 0xffffffff) * 506832829
    product3 = ((word & 0xffffff) * 506832829) & 0xffffffff
    return (product4 >> 16) & 65535, 65536 + (product3 >> 17)

def baseline(at, sequence, previous):
    heads = previous.copy()
    distances = {}
    for i in range(4):
        key = int.from_bytes(sequence[i:i+4], "little")
        ordinal = 32768 + ((at+i) & 32767)
        for width, head in enumerate(indices(key)):
            slot = (at+i) & 65535 if width == 0 else 65536 + ((at+i) & 32767)
            distances[slot] = (ordinal - heads.get(head, 0)) & 65535
            heads[head] = ordinal
    return heads, distances

def grouped(at, key, previous):
    heads = previous.copy()
    distances = {}
    first = 32768 + (at & 32767)
    for width, head in enumerate(indices(key)):
        slot = at & 65535 if width == 0 else 65536 + (at & 32767)
        distances[slot] = (first - heads.get(head, 0)) & 65535
        for i in range(1, 4):
            distances[slot+i] = 1
        heads[head] = first + 3
    return heads, distances

rng = Random(344)
ends = (1, 4, 16379, 16380, 16384, 32762, 32764, 32768, 49148, 65532, 65536, 98300)
cases = 0
for at in ends:
    assert (at & 16383) <= 16380
    for repeated in range(256):
        data = bytes([repeated]*7 + [rng.randrange(256)])
        word = int.from_bytes(data, "little")
        matches = ((word ^ (word >> 8)) & 0xffffffffffff) == 0
        assert matches
        original = {key: rng.randrange(32768+(at & 32767)) for key in indices(word)}
        assert baseline(at, data, original) == grouped(at, word, original)
        for i in range(7):
            changed = bytearray(data)
            changed[i] ^= 1
            w = int.from_bytes(changed, "little")
            assert ((w ^ (w >> 8)) & 0xffffffffffff) != 0
        cases += 1
print(f"{cases:,} admitted group layouts agree across window boundaries")
