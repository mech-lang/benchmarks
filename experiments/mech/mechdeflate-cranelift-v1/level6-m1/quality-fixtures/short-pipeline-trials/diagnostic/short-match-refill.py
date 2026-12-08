"""Check compressed size when matches refill less of the short dictionary."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import runpy
from statistics import geometric_mean
import sys


here = Path(__file__).resolve().parent
costs = runpy.run_path(str(here / 'short-encoding-cost.py'))
encode_cost = costs['encode_cost']
length_slot = costs['length_slot']
length_extra = costs['LENGTH_EXTRA']
extend = runpy.run_path(str(here / 'parser-cost.py'))['extend']


def parse(data, short_stride, long_stride, preserve_last, deep=2, strong_width=259, strong_depth=2):
    short_heads = [None] * 4096
    long_heads = [None] * 4096
    metrics = Counter()

    def slots(position):
        remaining = len(data) - position
        width = 8 if remaining >= 8 else min(4, remaining)
        word = int.from_bytes(data[position:position + width], 'little')
        short = (((word & 0xffffff) * 506832829) & 0xffffffff) >> 20
        long = (((word & 0xffffffffff) * 11400714819323198485) & 0xffffffffffffffff) >> 52
        return short, long

    def probe(position):
        maximum = min(258, len(data) - position)
        if maximum < 3:
            return 0, 0, 0
        short, long = slots(position)
        first = short_heads[short]
        last = long_heads[long] if first is not None and maximum >= 8 else None
        short_heads[short] = position
        long_heads[long] = position
        metrics['short_probes'] += 1
        best = (0, 0, 0)
        for previous in dict.fromkeys((first, last)):
            if previous is None or data[position:position + 3] != data[previous:previous + 3]:
                continue
            length = extend(data, position, previous, 3, maximum)
            distance = position - previous
            offset_extra = max(0, ((distance - 1) | 3).bit_length() - 2)
            gain = max(0, 5 * length - 8 - length_extra[length_slot[length]] - offset_extra)
            best = max(best, (gain, length, -distance))
        return best

    cursor = 0
    tokens = []
    while cursor + 3 <= len(data):
        gain, length, distance = probe(cursor)
        if gain == 0:
            cursor += 1
            continue
        # Ties keep the earlier position. Refill after the lookahead positions.
        chosen = (gain, 0, length, distance)
        lookahead = strong_depth if length >= strong_width else deep
        for offset in range(1, lookahead + 1):
            gain, length, distance = probe(cursor + offset)
            chosen = max(chosen, (max(0, gain - 2 * offset), -offset, length, distance))
        _, offset, length, distance = chosen
        start = cursor - offset
        tokens.append((start, length, -distance))
        end = start + length
        until = min(end, len(data) - 2)
        refill_start = cursor + 1 + lookahead
        for position in range(refill_start, until):
            refill_offset = position - refill_start
            last = preserve_last and position == until - 1
            short = last or (short_stride and refill_offset % short_stride == 0)
            long = last or (long_stride and refill_offset % long_stride == 0)
            if short or long:
                short_slot, long_slot = slots(position)
                if short:
                    short_heads[short_slot] = position
                    metrics['short_refills'] += 1
                if long:
                    long_heads[long_slot] = position
                    metrics['long_refills'] += 1
        cursor = end
    return tokens, dict(metrics)


def evaluate(data, config):
    tokens, visits = parse(data, *config)
    header, payload = encode_cost(data, tokens)
    return {'bytes': (header + payload + 7) // 8, 'header_bits': header,
            'payload_bits': payload, 'matches': len(tokens), 'visits': visits}


def main():
    inventory, output = map(Path, sys.argv[1:])
    inputs = {row['name']: Path(row['input']).read_bytes() for row in json.loads(inventory.read_bytes())
              if row['name'] in ('prefix-natural-1024', 'prefix-natural-1048576', '320-overlap')}
    full = inputs.pop('prefix-natural-1048576')
    # Use several disjoint short spans to check whether a result generalizes.
    for at in (1579, 14837, 108431, 316613, 519347, 1006741):
        inputs[f'natural-window-{at}'] = full[at:at + 1536]
    policies = [(1, 1, False), (1, 0, False), (1, 0, True), (1, 2, True), (1, 4, True),
                (2, 0, True), (2, 2, True), (3, 0, True), (4, 0, True), (4, 4, True),
                (0, 0, True), (0, 0, False)]
    result = {}
    for name, data in inputs.items():
        rows = [evaluate(data, spec) for spec in policies]
        if name == 'prefix-natural-1024':
            assert rows[0]['bytes'] == 466
        result[name] = {'input_sha256': sha256(data).hexdigest(), 'results': rows}
    output.write_text(json.dumps({'policies': policies, 'inputs': result}, indent=2) + '\n')
    for index, policy in enumerate(policies):
        rows = [entry['results'] for name, entry in result.items() if name.startswith('natural-window-')]
        print(policy, result['prefix-natural-1024']['results'][index],
              'window ratio', round(geometric_mean(row[index]['bytes'] / row[0]['bytes'] for row in rows), 4),
              flush=True)


if __name__ == '__main__':
    main()
