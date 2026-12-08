"""Check the halfword subtraction and all four-lane fingerprint masks."""
from random import Random

high = 0x8000800080008000
one = 0x0001000100010001
rng = Random(569)
for case in range(20_000):
    owner = rng.randrange(32768)
    positions = sorted((rng.randrange(-32768, owner+1) for _ in range(4)), reverse=True)
    raw = sum((value & 65535) << (16*i) for i, value in enumerate(positions))
    distances = (owner + 32768) * one - (raw ^ high)
    expired = distances & high
    packet = distances & ~(expired | (expired-(expired>>15)))
    actual = [(packet >> (16*i)) & 65535 for i in range(4)]
    assert actual == [owner-value if owner-value < 32768 else 0 for value in positions]
for diff in range(65536):
    mask = ~(((diff & 0x7777) + 0x7777) | diff) & 0x8888
    assert mask == sum(8 << (4*i) for i in range(4) if (diff >> (4*i)) & 15 == 0)
print("20,000 position records and all 65,536 packed tag masks agree")
