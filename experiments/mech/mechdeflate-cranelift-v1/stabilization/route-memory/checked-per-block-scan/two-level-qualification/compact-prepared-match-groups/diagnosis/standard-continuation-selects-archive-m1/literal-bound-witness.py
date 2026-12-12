from collections import Counter
from pathlib import Path
import json
import sys
import zlib


class Bits:
    def __init__(self, raw):
        self.raw, self.at = raw, 0

    def read(self, width):
        out = 0
        for bit in range(width):
            out |= ((self.raw[self.at // 8] >> (self.at % 8)) & 1) << bit
            self.at += 1
        return out


def codebook(lengths):
    counts = Counter(x for x in lengths if x)
    table, start = {}, {}
    slots = 0
    for width in range(1, 16):
        slots = (slots + counts[width - 1]) << 1
        start[width] = slots
    for symbol, width in enumerate(lengths):
        if width:
            asc = start[width]
            start[width] += 1
            table[width, asc] = symbol
    return table


def code(bits, table):
    value = 0
    for width in range(1, 16):
        value = (value << 1) | bits.read(1)
        if (width, value) in table:
            return table[width, value]
    raise ValueError('invalid canonical code')


fixed_widths = [8]*144 + [9]*112 + [7]*24 + [8]*8
fixed_litlen, fixed_dist = codebook(fixed_widths), codebook([5]*32)
length_bases = [3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258]
length_extra = [0]*8 + [x for x in range(1,6) for _ in range(4)] + [0]
distance_bases = [1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577]
distance_extra = [0]*4 + [x for x in range(1,14) for _ in range(2)]
permutation = [16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15]


def read_tree(bits):
    nl = bits.read(5)+257
    nd = bits.read(5)+1
    count = bits.read(4)+4
    lengths = [0]*19
    for sym in permutation[:count]:
        lengths[sym] = bits.read(3)
    precode = codebook(lengths)
    runs = []
    while len(runs) < nl + nd:
        sym = code(bits, precode)
        if sym < 16:
            runs.append(sym)
        elif sym == 16:
            runs.extend([runs[-1]]*(3+bits.read(2)))
        elif sym == 17:
            runs.extend([0]*(3+bits.read(3)))
        else:
            runs.extend([0]*(11+bits.read(7)))
    assert len(runs)==nl+nd
    return codebook(runs[:nl]), codebook(runs[nl:])


def read_blocks(raw):
    bits = Bits(raw)
    decoded, blocks = bytearray(), []
    done = False
    while not done:
        begin = len(decoded)
        done = bits.read(1)
        kind = bits.read(2)
        fixed_price, tokens = 7, Counter()
        if kind == 0:
            bits.read(-bits.at % 8)
            n, inverse = bits.read(16), bits.read(16)
            assert n ^ inverse == 65535
            for _ in range(n):
                value = bits.read(8)
                decoded.append(value)
                fixed_price += fixed_widths[value]
                tokens['literal'] += 1
        else:
            assert kind in (1,2)
            litlen, distance = (fixed_litlen,fixed_dist) if kind == 1 else read_tree(bits)
            while True:
                symbol = code(bits, litlen)
                if symbol < 256:
                    decoded.append(symbol)
                    fixed_price += fixed_widths[symbol]
                    tokens['literal'] += 1
                elif symbol == 256:
                    break
                else:
                    offset = symbol - 257
                    extra_len = length_extra[offset]
                    length = length_bases[offset] + bits.read(extra_len)
                    dist_slot = code(bits, distance)
                    extra_dist = distance_extra[dist_slot]
                    distance_ = distance_bases[dist_slot] + bits.read(extra_dist)
                    for _ in range(length):
                        decoded.append(decoded[-distance_])
                    fixed_price += fixed_widths[symbol] + extra_len + 5 + extra_dist
                    tokens['match'] += 1
        blocks.append((begin,len(decoded),kind,fixed_price,dict(tokens)))
    return bytes(decoded), blocks


manifest, out = map(Path, sys.argv[1:])
cases = {'reymont-prefix-1024','prefix-natural-1024','prefix-repeated-1024','prefix-random-4096'}
records = []
for case in json.loads(manifest.read_text()):
    if case['name'] not in cases:
        continue
    data = Path(case['input']).read_bytes()
    prefix = Path(case['prefix']).read_bytes()
    stream = Path(case['expected']).read_bytes()
    assert stream.startswith(prefix)
    stream=stream[len(prefix):]
    decoded, blocks=read_blocks(stream)
    assert decoded==zlib.decompress(stream,-15)==data
    rows=[]
    for begin,end,kind,fixed,tokens in blocks:
        length=end-begin
        frequencies=Counter(decoded[begin:end])
        lower=sum(count*max(0,length.bit_length()-1-(count-1).bit_length()) for count in frequencies.values())
        rows.append({'length':length,'block_type':kind,'literal_lower_bound_bits':lower,
                     'fixed_price_from_existing_path_bits':fixed,'tokens':tokens})
    records.append({'case':case['name'],'raw_bytes':len(stream),'blocks':rows})
out.write_text(json.dumps(records,indent=2)+'\n')
print(json.dumps(records))
