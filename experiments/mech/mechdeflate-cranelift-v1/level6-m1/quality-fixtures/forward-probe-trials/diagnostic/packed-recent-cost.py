"""Model several recent matches from one packed dictionary bucket."""

from argparse import ArgumentParser
from array import array
from hashlib import sha256
import json
from pathlib import Path
import runpy


support = runpy.run_path(str(Path(__file__).with_name('sparse-forward-cost.py')))
BLOCK, HASH_BITS, MASK32, MASK64, NEAR_MULTIPLIER, LONG_MULTIPLIER = (
    support[name] for name in ('BLOCK', 'HASH_BITS', 'MASK32', 'MASK64', 'NEAR_MULTIPLIER', 'LONG_MULTIPLIER')
)
WIDTH32, WIDTH64, match, evaluate = (
    support[name] for name in ('WIDTH32', 'WIDTH64', 'match', 'evaluate')
)

POLICIES = ((2, 0), (3, 0), (2, 5), (2, 6), (2, 8), (3, 6), (3, 8))


def recency_candidates(data, count, far_width):
    recent = array('Q', [0]) * (1 << HASH_BITS)
    far = array('I', [0]) * (1 << HASH_BITS)
    far_mask = (1 << (far_width * 8)) - 1
    result = []
    for begin in range(0, len(data), BLOCK):
        span = min(BLOCK, len(data) - begin)
        rows = tuple(array('I', [0]) * span for _ in range(count + bool(far_width)))
        for at in range(span):
            position = begin + at
            available = len(data) - position
            if available < 4:
                continue
            wide = available >= 8
            maximum = min(258, span - at)
            word = (WIDTH64 if wide else WIDTH32).unpack_from(data, position)[0]
            slot = (((word & MASK32) * NEAR_MULTIPLIER) & MASK32) >> (32 - HASH_BITS)
            group = recent[slot]
            newest = group >> 32
            offsets = (0, group & 65535, (group >> 16) & 65535)
            positions = [newest - offset if offset or which == 0 else 0
                         for which, offset in enumerate(offsets[:count])]
            for which, previous in enumerate(positions):
                rows[which][at] = match(data, word, position, previous, maximum, 4, wide)
            if far_width and wide:
                long_slot = (((word & far_mask) * LONG_MULTIPLIER) & MASK64) >> (64 - HASH_BITS)
                previous = far[long_slot]
                far[long_slot] = position + 1
                if previous not in positions:
                    rows[count][at] = match(data, word, position, previous, maximum, far_width, wide)
            offset = position + 1 - newest
            previous_offset = offset + offsets[1]
            first = offset if newest and offset < 32768 else 0
            second = previous_offset if offsets[1] and previous_offset < 32768 else 0
            recent[slot] = ((position + 1) << 32) | (second << 16) | first
        result.append((rows, ()))
    return result


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('verified', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--focus', nargs='+', required=True)
    parser.add_argument('--recent-only', action='store_true', help='Use three recent positions and one eight-byte key.')
    parser.add_argument('--shortenings', nargs='+', type=int, choices=(0, 1, 2), default=(2,))
    args = parser.parse_args()
    inventory = {row['name']: row for row in json.loads(args.inventory.read_bytes())}
    targets = json.loads(args.verified.read_bytes())
    result = {}
    for name in args.focus:
        fixture = inventory[name]
        data = Path(fixture['input']).read_bytes()
        assert sha256(data).hexdigest() == fixture['input_sha256']
        rows = []
        for count, far_width in (((3, 8),) if args.recent_only else POLICIES):
            matches = recency_candidates(data, count, far_width)
            for stride in (1, 2):
                policy = (0, 0, 1) if stride == 1 else (16, 2, 2)
                for slack in args.shortenings:
                    rows.append({'recent_positions': count, 'far_key_bytes': far_width, 'probe_stride': stride,
                                 'shortenings': slack, **evaluate(data, matches, policy, slack=slack)})
        target = targets[name]['libdeflate']['bytes']
        result[name] = {'sha256': fixture['input_sha256'], 'libdeflate_bytes': target, 'trials': rows}
        print(name, f'libdeflate {target} bytes',
              [(row['recent_positions'], row['far_key_bytes'], row['probe_stride'], row['shortenings'], row['bytes'])
               for row in rows],
              flush=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
