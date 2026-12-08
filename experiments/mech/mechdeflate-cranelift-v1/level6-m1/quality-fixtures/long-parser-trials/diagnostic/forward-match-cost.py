"""Evaluate forward match selection using sparse backpointers and bounded match sets."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import runpy


HERE = Path(__file__).resolve().parent
parser_support = runpy.run_path(str(HERE / 'parser-cost.py'))
make_candidates = parser_support['candidates']
histograms = parser_support['histograms']
length_slot = parser_support['LSLOTS']
distance_slot = parser_support['DSLOTS']
cost_support = runpy.run_path(str(HERE / 'short-encoding-cost.py'))
LENGTH_EXTRA = cost_support['LENGTH_EXTRA']
encode_cost = cost_support['encode_cost']
widths = cost_support['widths']

MATCH_SETS = (
    ((4, 1), (8, 1)),
    ((4, 2), (8, 1)),
    ((4, 1), (5, 1), (8, 1)),
    ((3, 1), (5, 1), (8, 1)),
)
MODELS = ('flat-five', 'flat-six', 'sampled-literals', 'sampled-tokens')
FIXTURES = (
    'prefix-natural-4096', 'prefix-natural-8192', 'prefix-natural-16384', 'prefix-natural-32768',
    'heldout-slides-65537', 'prefix-natural-65536', 'prefix-natural-131072',
)


def sample_tokens(rows, limit):
    tokens = []
    at = 0
    while at < limit:
        first = max(rows[at], default=(0, 0), key=lambda pair: (pair[0], -pair[1]))
        following = max(rows[at + 1], default=(0, 0), key=lambda pair: (pair[0], -pair[1])) if at + 1 < limit else (0, 0)
        length, distance = first
        if length < 4 or following[0] > length + 1 or at + length > limit:
            at += 1
            continue
        tokens.append((at, length, distance))
        at += length
    return tokens


def prices(data, rows, model):
    native_scale = 8
    if model.startswith('flat-'):
        literal_bits = 5 if model == 'flat-five' else 6
        base_bits = 8 if model == 'flat-five' else 10
        return ([literal_bits * native_scale] * 256, [4 * native_scale] * 29,
                [(base_bits - 4) * native_scale] * 30)
    sample_size = min(4096, len(data))
    sample = data[:sample_size]
    if model == 'sampled-literals':
        counts = Counter(sample)
        for symbol in range(256):
            counts[symbol] += 1
        book = widths(counts, 14)
        return ([book[symbol] * native_scale for symbol in range(256)],
                [4 * native_scale] * 29, [5 * native_scale] * 30)
    lit, dst, _ = histograms(sample, sample_tokens(rows, sample_size))
    for symbol in range(286):
        lit[symbol] += 1
    for slot in range(30):
        dst[slot] += 3
    literal_book, distance_book = widths(lit, 14), widths(dst, 15)
    return ([literal_book[symbol] * native_scale for symbol in range(256)],
            [literal_book[symbol] * native_scale for symbol in range(257, 286)],
            [distance_book[slot] * native_scale for slot in range(30)])


def forward_plan(data, rows, models, slack):
    scale = 8
    literals, lengths, offsets = models
    prefix = [0]
    for byte in data:
        prefix.append(prefix[-1] + literals[byte])
    length_prices = [lengths[slot] + scale * LENGTH_EXTRA[slot] for slot in length_slot]
    distance_prices = [offsets[slot] + scale * max(0, slot // 2 - 1) for slot in distance_slot]
    # A node is finalized when the scan reaches its end position. All of
    # its candidate starts have already passed. Later nodes can then retain
    # that position as a backpointer without copying the preceding literals.
    savings = [0] * (len(data) + 1)
    trace = [None] * (len(data) + 1)
    previous_end = 0
    relaxations = 0
    for at, choices in enumerate(rows):
        if savings[at] > savings[previous_end]:
            previous_end = at
        price_to_here = savings[previous_end] - prefix[at]
        for width, distance in choices:
            offset_price = distance_prices[distance]
            for length in range(width, max(3, width - slack) - 1, -1):
                end = at + length
                gain = price_to_here + prefix[end] - length_prices[length] - offset_price
                if gain <= max(savings[end], savings[previous_end]):
                    continue
                savings[end] = gain
                trace[end] = (previous_end, length, distance)
                relaxations += 1
    stop = len(data) if savings[-1] > savings[previous_end] else previous_end
    tokens = []
    while stop:
        parent, length, distance = trace[stop]
        tokens.append((stop - length, length, distance))
        stop = parent
    tokens.reverse()
    return tokens, relaxations


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('verified', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--focus', nargs='+', default=FIXTURES)
    args = parser.parse_args()
    pins = json.loads(args.verified.read_bytes())
    inventory = {row['name']: row for row in json.loads(args.inventory.read_bytes())}
    output = {}
    choices = {}
    for fixture in args.focus:
        case = inventory[fixture]
        data = Path(case['input']).read_bytes()
        digest = sha256(data).hexdigest()
        assert digest == case['input_sha256']
        target = pins[fixture]['libdeflate']['bytes']
        if digest not in choices:
            results = []
            for match_set in MATCH_SETS:
                rows, probes = make_candidates(data, match_set)
                for mode in MODELS:
                    costs = prices(data, rows, mode)
                    for slack in (0, 2):
                        tokens, relaxations = forward_plan(data, rows, costs, slack)
                        header, payload = encode_cost(data, tokens)
                        results.append({'matches': match_set, 'probes': probes, 'model': mode, 'slack': slack,
                                        'relaxations': relaxations, 'tokens': len(tokens), 'header_bits': header,
                                        'payload_bits': payload, 'estimated_bytes': (header + payload + 7) // 8})
            choices[digest] = sorted(results, key=lambda row: row['estimated_bytes'])
        output[fixture] = {'input_sha256': digest, 'input_bytes': len(data),
                           'libdeflate_bytes': target, 'trials': choices[digest]}
        print(fixture, f'libdeflate {target} bytes', choices[digest][:3], flush=True)
    args.output.write_text(json.dumps(output, indent=2) + '\n')


if __name__ == '__main__':
    main()
