"""Deterministic stream probes using the frozen development generator's draw order."""
from random import Random


def cases(seed):
    rng = Random(seed)
    lengths = [*range(48), *(2**e+d for e in range(6,19) for d in range(-2,3)),
               1048575, 1048576, 1048577, 2097169]
    remap = bytes(min(i//20,7) for i in range(256))
    for n in lengths:
        yield 'raw', rng.randbytes(n)
        size = rng.randint(1,511)
        pattern = rng.randbytes(size)
        yield 'period', (pattern * (n//size+1))[:n]
        yield 'skewed', rng.randbytes(n).translate(remap)
        if n >= 100:
            cut = rng.randint(30,n-30)
            yield 'transition', rng.randbytes(cut) + bytes(n-cut)
