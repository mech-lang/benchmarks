"""Evaluate skipping probes inside a candidate match with the native hash policy."""

from argparse import ArgumentParser
from array import array
from hashlib import sha256
import json
from pathlib import Path
import runpy
from struct import Struct
from subprocess import check_output

from deflate_blocks import blocks


HERE = Path(__file__).resolve().parent
costs = runpy.run_path(str(HERE / 'short-encoding-cost.py'))
measure_cost = costs['encode_cost']
histograms = costs['histograms']
LENGTH_GAINS = [max(0, 6 * length - 10 - costs['LENGTH_EXTRA'][slot])
                for length, slot in enumerate(costs['length_slot'])]
DISTANCE_EXTRA = [max(0, ((distance - 1) | 3).bit_length() - 2)
                  for distance in range(32768)]

BLOCK = 65536
HASH_BITS = 16
NEAR_MULTIPLIER = 506832829
LONG_MULTIPLIER = 11400714819323198485
MASK32 = (1 << 32) - 1
MASK40 = (1 << 40) - 1
MASK64 = (1 << 64) - 1
WIDTH64 = Struct('<Q')
WIDTH32 = Struct('<I')

# Each policy uses the same dictionary writes. When a candidate
# exceeds the threshold, delay probes inside that match until its
# last two bytes, or visit every other position in the same region.
POLICIES = (
    ('all', 0, 0, 1),
    ('skip-8', 8, 2, 0),
    ('skip-12', 12, 2, 0),
    ('skip-16', 16, 2, 0),
    ('skip-24', 24, 2, 0),
    ('skip-32', 32, 2, 0),
    ('stride-8', 8, 2, 2),
    ('stride-12', 12, 2, 2),
    ('stride-16', 16, 2, 2),
)


def match(data, word, position, previous, maximum, minimum, wide):
    if previous == 0 or maximum < minimum:
        return 0
    distance = position + 1 - previous
    if not 0 < distance < 32768:
        return 0
    index = previous - 1
    reader = WIDTH64 if wide else WIDTH32
    loaded = reader.size
    difference = word ^ reader.unpack_from(data, index)[0]
    identical = ((difference & -difference).bit_length() - 1) // 8 if difference else loaded
    length = min(identical, maximum)
    if length == loaded:
        while length + 8 <= maximum and data[position + length:position + length + 8] == data[index + length:index + length + 8]:
            length += 8
        while length < maximum and data[position + length] == data[index + length]:
            length += 1
    return (length << 16) | distance if length >= minimum else 0


def candidates(data):
    tables = tuple(array('I', [0]) * (1 << HASH_BITS) for _ in range(3))
    result = []
    for begin in range(0, len(data), BLOCK):
        span = min(BLOCK, len(data) - begin)
        rows = tuple(array('I', [0]) * span for _ in range(3))
        avoided = [0, 0]
        for at in range(span):
            position = begin + at
            available = len(data) - position
            if available < 4:
                continue
            wide = available >= 8
            maximum = min(258, span - at)
            word = (WIDTH64 if wide else WIDTH32).unpack_from(data, position)[0]
            near = (((word & MASK32) * NEAR_MULTIPLIER) & MASK32) >> (32 - HASH_BITS)
            a = tables[0][near]
            tables[0][near] = position + 1
            first = match(data, word, position, a, maximum, 4, wide)
            rows[0][at] = first
            if not wide:
                continue
            middle = (((word & MASK40) * LONG_MULTIPLIER) & MASK64) >> (64 - HASH_BITS)
            far = ((word * LONG_MULTIPLIER) & MASK64) >> (64 - HASH_BITS)
            b, c = tables[1][middle], tables[2][far]
            tables[1][middle] = tables[2][far] = position + 1
            second = match(data, word, position, b, maximum, 5, wide) if b != a else 0
            third = match(data, word, position, c, maximum, 8, wide) if c not in (a, b) else 0
            rows[1][at] = second
            rows[2][at] = third
            live = a != 0 and position + 1 - a < 32768
            if not live or maximum < 5 or first >> 16 >= 5:
                assert not second
                avoided[0] += 1
            if not live or maximum < 8 or first >> 16 >= 8 or second >> 16 >= 8:
                assert not third
                avoided[1] += 1
        result.append((rows, avoided))
    return result


def estimate_plan(rows, threshold, tail, stride, slack=2):
    span = len(rows[0])
    entries = [0] * (span + 1)
    parent = 0
    score = 0
    quiet_until = 0
    next_probe = 0
    stats = [0, 0, 0]
    for at, options in enumerate(zip(*rows, strict=True)):
        saving = entries[at] >> 41
        if saving > score:
            parent = at
            score = saving
        if at < next_probe:
            continue
        stats[0] += 1
        longest = 0
        edge_base = parent << 24
        for candidate in options:
            if not candidate:
                continue
            stats[1] += 1
            width, distance = candidate >> 16, candidate & 65535
            edge = edge_base | (distance << 9)
            extra = DISTANCE_EXTRA[distance]
            for length in range(width, max(3, width - slack) - 1, -1):
                gain = LENGTH_GAINS[length] - extra
                end = at + length
                if gain <= 0 or score + gain <= entries[end] >> 41:
                    continue
                entries[end] = ((score + gain) << 41) | edge | length
                stats[2] += 1
                # A proposed shorter alternative does not start a skipped
                # span unless the original match also wins its own slot.
                if length == width:
                    longest = max(width, longest)
        if threshold and longest >= threshold:
            quiet_until = max(quiet_until, at + longest - tail)
        if quiet_until > at + 1:
            next_probe = min(at + stride, quiet_until) if stride else quiet_until
        else:
            next_probe = at + 1
    stop = span if entries[-1] >> 41 > score else parent
    tokens = []
    while stop:
        choice = entries[stop]
        length = choice & 511
        distance = (choice >> 9) & 32767
        tokens.append((stop - length, length, distance))
        stop = (choice >> 24) & 131071
    return list(reversed(tokens)), stats


def block_cost(data, tokens, bit_offset):
    header, payload = measure_cost(data, tokens)
    literal, distances, extra = histograms(data, tokens)
    fixed = 10 + extra + 5 * sum(distances.values())
    for symbol, count in literal.items():
        width = 8 if symbol < 144 else 9 if symbol < 256 else 0 if symbol == 256 else 7 if symbol < 280 else 8
        fixed += count * width
    stored = 35 + (-(bit_offset + 3) % 8) + 40 * ((len(data) - 1) // 65535) + 8 * len(data)
    cost, kind = min((stored, 0), (fixed, 1), (header + payload, 2))
    return cost, kind


def evaluate(data, rows, policy, native=None, slack=2):
    bit_offset = 0
    counts = [0, 0, 0]
    matches = 0
    for index, (choices, _) in enumerate(rows):
        begin = index * BLOCK
        end = min(begin + BLOCK, len(data))
        tokens, step = estimate_plan(choices, *policy, slack=slack)
        cost, kind = block_cost(data[begin:end], tokens, bit_offset)
        bit_offset += cost
        if native is not None:
            block = native[index]
            assert (begin, end, kind, cost) == (block['start'], block['stop'], block['kind'], block['bits'])
            expected = [[begin + at, width, distance] for at, width, distance in tokens]
            assert kind == 0 or expected == block['tokens'], (begin, tokens[:8], block['tokens'][:8])
        matches += len(tokens)
        for i, value in enumerate(step):
            counts[i] += value
    return {'bytes': (bit_offset + 7) // 8, 'tokens': matches,
            'probed_positions': counts[0], 'positive_candidates': counts[1], 'path_updates': counts[2]}


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('verified', type=Path)
    parser.add_argument('worker', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--focus', nargs='+', required=True)
    args = parser.parse_args()
    inventory = {row['name']: row for row in json.loads(args.inventory.read_bytes())}
    targets = json.loads(args.verified.read_bytes())
    result = {}
    for name in args.focus:
        fixture = inventory[name]
        data = Path(fixture['input']).read_bytes()
        assert sha256(data).hexdigest() == fixture['input_sha256']
        stream = check_output([args.worker, fixture['input'], fixture['prefix'], str(fixture['capacity']), '--verify'])
        native = blocks(stream[fixture['prefix_bytes']:], data)
        choices = candidates(data)
        assert len(native) == len(choices)
        trials = {}
        for label, *policy in POLICIES:
            trials[label] = evaluate(data, choices, policy, native if label == 'all' else None)
        assert trials['all']['bytes'] == len(stream) - fixture['prefix_bytes']
        target = targets[name]['libdeflate']['bytes']
        result[name] = {'sha256': fixture['input_sha256'], 'input_bytes': len(data),
                        'libdeflate_bytes': target,
                        'redundant_mid_reads': sum(skipped[0] for _, skipped in choices),
                        'redundant_far_reads': sum(skipped[1] for _, skipped in choices),
                        'trials': trials}
        print(name, f'libdeflate {target} bytes', result[name]['redundant_mid_reads'], result[name]['redundant_far_reads'],
              [(label, row['bytes'], row['probed_positions']) for label, row in trials.items()], flush=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
