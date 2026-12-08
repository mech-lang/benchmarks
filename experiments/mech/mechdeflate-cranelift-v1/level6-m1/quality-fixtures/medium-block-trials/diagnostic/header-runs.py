"""Compare DEFLATE code-length run encodings on actual decoded headers."""

from collections import Counter
from itertools import product
from pathlib import Path
import json
import runpy
import subprocess
import sys
import zlib

from deflate_blocks import Bits, Huffman, PRECODE_ORDER, blocks


def inspect_header(stream):
    bits = Bits(stream)
    bits.take(1)
    assert bits.take(2) == 2
    literal = bits.take(5) + 257
    distance = bits.take(5) + 1
    explicit = bits.take(4) + 4
    lengths = [0] * 19
    for symbol in PRECODE_ORDER[:explicit]:
        lengths[symbol] = bits.take(3)
    precode = Huffman(lengths)
    expanded = []
    tokens = []
    while len(expanded) < literal + distance:
        token = precode.decode(bits)
        repeat = {16:(2,3),17:(3,3),18:(7,11)}.get(token)
        count = bits.take(repeat[0]) + repeat[1] if repeat else 1
        emitted = (expanded[-1] if token == 16 else 0) if repeat else token
        expanded.extend([emitted]*count)
        tokens.append(token)
    assert len(expanded) == literal + distance
    return expanded, tokens, bits.offset


def run_policy(lengths, zero_ceiling, nonzero_minimum):
    tokens = []
    begin = 0
    while begin < len(lengths):
        end = begin+1
        value = lengths[begin]
        while end < len(lengths) and lengths[end] == value:
            end += 1
        position = begin
        while position < end:
            remaining = end-position
            if value == 0 and remaining >= zero_ceiling:
                symbol, span = 18, min(remaining,138)
            elif value == 0 and remaining >= 3:
                symbol, span = 17, min(remaining,10)
            elif value and position != begin and remaining >= nonzero_minimum:
                symbol, span = 16, min(remaining,6)
            else:
                symbol, span = value,1
            tokens.append(symbol)
            position += span
        begin = end
    return tokens


def optimized_header(lengths, tokens, get_lengths):
    weights = get_lengths(Counter(tokens))
    extra = {16:2,17:3,18:7}
    inf = 10**9
    best = [inf] * (len(lengths)+1)
    best[-1] = 0
    selected = [None] * len(lengths)
    for at in range(len(lengths)-1,-1,-1):
        value = lengths[at]
        options = [(value,1)]
        end = at + 1
        while end < len(lengths) and lengths[end] == value:
            end += 1
        count = end-at
        if value == 0:
            options.extend((17,k) for k in range(3,min(count,10)+1))
            options.extend((18,k) for k in range(11,min(count,138)+1))
        if at and value == lengths[at-1]:
            options.extend((16,k) for k in range(3,min(count,6)+1))
        cost, symbol, span = min((weights.get(symbol,7)+extra.get(symbol,0)+best[at+span], symbol, span)
                                 for symbol, span in options)
        best[at] = cost
        selected[at] = symbol, span
    at = 0
    result = []
    while at < len(lengths):
        symbol, span = selected[at]
        result.append(symbol)
        at += span
    return result


def header_cost(tokens, get_lengths):
    frequencies = Counter(tokens)
    weights = get_lengths(frequencies)
    if len(weights) < 2 or max(weights.values()) > 7:
        return None
    symbols = max(4, max(1+PRECODE_ORDER.index(code) for code in weights))
    extra = {16:2,17:3,18:7}
    return 17 + 3*symbols + sum(n*(weights[code]+extra.get(code,0)) for code,n in frequencies.items())


def main():
    inventory, fixture_name, output, *actors = sys.argv[1:]
    fixture = next(row for row in json.loads(Path(inventory).read_bytes()) if row['name'] == fixture_name)
    data = Path(fixture['input']).read_bytes()
    get_lengths = runpy.run_path(str(Path(__file__).with_name('parser-cost.py')))['lengths']
    result = {}
    for actor in actors:
        label, worker = actor.split('=',1)
        stream = subprocess.check_output([worker,fixture['input'],fixture['prefix'],
                                          str(fixture['capacity']),'--verify'])[fixture['prefix_bytes']:]
        assert zlib.decompress(stream,-15) == data
        sizes = blocks(stream,data)
        assert len(sizes)==1 and sizes[0]['kind']==2
        widths, tokens, current = inspect_header(stream)
        baseline_cost = header_cost(tokens,get_lengths)
        assert baseline_cost == current, (label,current,baseline_cost)
        remaining = sizes[0]['bits'] - current
        choices = []
        for zeros, nonzero in product(range(11,21),range(3,7)):
            price = header_cost(run_policy(widths,zeros,nonzero),get_lengths)
            if price is not None:
                choices.append({'zero_cutoff':zeros,'repeat_minimum':nonzero,'header_bits':price,
                                'total_bytes':(price+remaining+7)//8})
        optimized = tokens
        attempts = []
        for _ in range(5):
            optimized = optimized_header(widths,optimized,get_lengths)
            price = header_cost(optimized,get_lengths)
            attempts.append({'header_bits':price,'total_bytes':(price+remaining+7)//8})
        choices.sort(key=lambda item: item['header_bits'])
        result[label] = {'current_header_bits':current, 'payload_bits':remaining, 'current_bytes':len(stream),
                         'policies':choices, 'fixed_weights_trials':attempts}
        print(label,'header',current,'payload',remaining,'bytes',len(stream),
              'cheapest policy',choices[0],'best weighted',min(attempts,key=lambda attempt:attempt['header_bits']))
    Path(output).write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
