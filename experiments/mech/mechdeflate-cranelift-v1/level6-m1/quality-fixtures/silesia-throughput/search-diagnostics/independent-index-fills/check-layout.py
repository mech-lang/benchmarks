"""Check that interleaving the table updates or completing either pass first agrees."""
from random import Random

def hash_slot(word, width):
    if width == 3:
        return 65536 + ((((word & 0xffffff) * 506832829) & 0xffffffff) >> 17)
    return ((word * 506832829) >> 16) & 65535

def advance(heads, links, at, key, width):
    slot = hash_slot(key, width)
    ordinal = 32768 + (at % 32768)
    link = at % 65536 if width == 4 else 65536 + at % 32768
    links[link] = (ordinal - heads[slot]) % 65536
    heads[slot] = ordinal

def index(source, passes):
    heads, links = [0] * 98304, [0] * 98304
    for begin in range(0, len(source) - 4, 16384):
        if begin % 32768 == 0:
            heads = [max(0, value - 32768) for value in heads]
        end = min(begin + 16384, len(source) - 4)
        for widths in passes:
            for at in range(begin, end):
                key = int.from_bytes(source[at:at+4], 'little')
                for width in widths:
                    advance(heads, links, at, key, width)
    return heads, links

rng = Random(614)
data = (b'abaca' * 2600 + rng.randbytes(15111)) * 4 + b'fringe'
assert index(data, ((3, 4),)) == index(data, ((3,), (4,))) == index(data, ((4,), (3,)))
print(f'{len(data) - 4:,} colliding and noncolliding positions agree through both traversal epochs and tail')
