"""Read raw DEFLATE block and token summaries for benchmark diagnosis."""

from collections import Counter
from pathlib import Path
import json
import subprocess
import sys
import zlib


class Bits:
    def __init__(self, stream):
        self.stream = stream
        self.offset = 0

    def peek(self, width):
        at, skip = divmod(self.offset, 8)
        word = int.from_bytes(self.stream[at:at + 4], 'little')
        return (word >> skip) & ((1 << width) - 1)

    def take(self, width):
        value = self.peek(width)
        self.offset += width
        assert self.offset <= len(self.stream) * 8
        return value


class Huffman:
    def __init__(self, lengths):
        self.width = max(lengths)
        self.codes = [None] * (1 << self.width)
        counts = Counter(length for length in lengths if length)
        code = 0
        next_code = {}
        for width in range(1, self.width + 1):
            code = (code + counts[width - 1]) << 1
            next_code[width] = code
        for symbol, width in enumerate(lengths):
            if not width:
                continue
            code = next_code[width]
            next_code[width] += 1
            low = int(f'{code:0{width}b}'[::-1], 2)
            for key in range(low, len(self.codes), 1 << width):
                self.codes[key] = (symbol, width)

    def decode(self, bits):
        symbol, width = self.codes[bits.peek(self.width)]
        bits.take(width)
        return symbol


LENGTH_BASE = (3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258)
LENGTH_EXTRA = (0,) * 8 + (1,) * 4 + (2,) * 4 + (3,) * 4 + (4,) * 4 + (5,) * 4 + (0,)
PRECODE_ORDER = (16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15)
FIXED_SYMBOLS = Huffman([8] * 144 + [9] * 112 + [7] * 24 + [8] * 8)
FIXED_DISTANCES = Huffman([5] * 32)


def dynamic(bits):
    literal_count = bits.take(5) + 257
    distance_count = bits.take(5) + 1
    precode_count = bits.take(4) + 4
    precode_lengths = [0] * 19
    for i in PRECODE_ORDER[:precode_count]:
        precode_lengths[i] = bits.take(3)
    precode = Huffman(precode_lengths)
    lengths = []
    while len(lengths) < literal_count + distance_count:
        code = precode.decode(bits)
        if code < 16:
            lengths.append(code)
        elif code == 16:
            lengths.extend([lengths[-1]] * (bits.take(2) + 3))
        elif code == 17:
            lengths.extend([0] * (bits.take(3) + 3))
        else:
            lengths.extend([0] * (bits.take(7) + 11))
    assert len(lengths) == literal_count + distance_count
    return Huffman(lengths[:literal_count]), Huffman(lengths[literal_count:])


def blocks(stream, expected):
    bits = Bits(stream)
    position = 0
    rows = []
    while True:
        bit_start = bits.offset
        start = position
        final = bits.take(1)
        kind = bits.take(2)
        literals = 0
        matches = Counter()
        distance_slots = Counter()
        tokens = []
        if kind == 0:
            bits.take((-bits.offset) % 8)
            length = bits.take(16)
            assert length ^ bits.take(16) == 65535
            bits.offset += 8 * length
            position += length
            literals = length
        else:
            symbols, distances = (FIXED_SYMBOLS, FIXED_DISTANCES) if kind == 1 else dynamic(bits)
            header_bits = bits.offset - bit_start
            while (symbol := symbols.decode(bits)) != 256:
                if symbol < 256:
                    assert expected[position] == symbol
                    position += 1
                    literals += 1
                    continue
                slot = symbol - 257
                length = LENGTH_BASE[slot] + bits.take(LENGTH_EXTRA[slot])
                distance_slot = distances.decode(bits)
                extra = max(0, distance_slot // 2 - 1)
                base = distance_slot + 1 if distance_slot < 4 else ((2 + (distance_slot & 1)) << extra) + 1
                distance = base + bits.take(extra)
                assert expected[position:position + length] == expected[position - distance:position - distance + length]
                matches[length] += 1
                distance_slots[distance_slot] += 1
                tokens.append([position, length, distance])
                position += length
        rows.append(dict(start=start, stop=position, kind=kind, bits=bits.offset-bit_start,
                         header_bits=header_bits if kind else 0, literals=literals,
                         matches=dict(sorted(matches.items())), distance_slots=dict(sorted(distance_slots.items())),
                         tokens=tokens))
        if final:
            assert position == len(expected)
            assert (bits.offset + 7) // 8 == len(stream)
            return rows


if __name__ == '__main__':
    index = Path(sys.argv[1])
    fixture = sys.argv[2]
    output = Path(sys.argv[3])
    case = next(x for x in json.loads(index.read_bytes()) if x['name'] == fixture)
    inputs = [case['input'], case['prefix'], str(case['capacity'])]
    raw = Path(case['input']).read_bytes()
    for actor in sys.argv[4:]:
        label, worker = actor.split('=', 1)
        stream = subprocess.check_output([worker, *inputs, '--verify'])[case['prefix_bytes']:]
        assert zlib.decompress(stream, -15) == raw
        data = blocks(stream, raw)
        print(label, len(stream), [(b['kind'], b['start'], b['stop'], round(b['bits']/8, 1), b['literals'], len(b['tokens'])) for b in data])
        (output/f'{fixture}-{label}-blocks.json').write_text(json.dumps(data)+'\n')
