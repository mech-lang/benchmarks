"""Screen match searches that reuse the four-byte index at a shifted position."""

from argparse import ArgumentParser
from bisect import bisect_left
from collections import defaultdict
from functools import cache
from itertools import product
import json
from pathlib import Path
import runpy


def bucket(data, position):
    key = int.from_bytes(data[position:position + 4], 'little')
    return ((key * 506832829) & 0xffffffff) >> 16 if position else 0


class History:
    def __init__(self, data):
        self.data = data
        self.end = len(data)
        self.slots = [bucket(data, at) for at in range(self.end - 3)]
        self.links = []
        self.groups = defaultdict(list)
        for at, slot in enumerate(self.slots):
            group = self.groups[slot]
            self.links.append(group[-1] if group else -1)
            group.append(at)
        self.width = cache(self.match_width)

    def match_width(self, position, earlier):
        maximum = min(258, self.end - position)
        data = self.data
        if data[position:position + 4] != data[earlier:earlier + 4]:
            return 0
        width = 4
        while width < maximum and data[position + width] == data[earlier + width]:
            width += 1
        return width

    def shifted_head(self, position, shift):
        group = self.groups[self.slots[position + shift]]
        before = bisect_left(group, position)
        return group[before - 1] if before else -1

    def plan(self, minimum, short_depth, shifted_depth, limit_shift, adaptive, rescue):
        counts = dict.fromkeys(('direct', 'shifted', 'rescued', 'projected_probes', 'probes', 'matches'), 0)
        tokens = []

        def scan(position, node, budget, shift, best, distance, nice, lane):
            minimum = 4 + shift
            while node >= shift and budget and best < nice:
                counts[lane] += 1
                earlier = node - shift
                length = self.width(position, earlier)
                offset = position - earlier
                if length >= minimum and (length > best or (length == best and distance and offset < distance)):
                    best, distance = length, offset
                node = self.links[node]
                budget -= 1
            return node, best, distance

        def probe(position, floor, lazy):
            available = self.end - position
            if available < 5:
                return floor, 0
            counts['probes'] += 1
            nice = min(available, 65)
            short = max(1, short_depth // 2) if lazy else short_depth
            longer = max(1, shifted_depth // 2) if lazy else shifted_depth
            shift = min(limit_shift, max(1, floor - 3)) if adaptive else limit_shift
            head = self.links[position]
            if available >= 4 + shift and floor + 1 >= 4 + shift:
                # Check the nearest predecessor in the ordinary chain as it
                # can precede us by less than the shifted key's width.
                short = min(short, shift)
            older, best, distance = scan(position, head, short, 0, floor, 0, nice, 'direct')
            if best < nice and available >= 4 + shift:
                node = self.shifted_head(position, shift)
                counts['projected_probes'] += 1
                _, best, distance = scan(position, node, longer, shift, best, distance, nice, 'shifted')
            if not distance and older != -1:
                _, best, distance = scan(position, older, rescue, 0, best, distance, nice, 'rescued')
            return best, distance

        position = 0
        while self.end - position >= 5:
            length, distance = probe(position, minimum - 1, False)
            if not distance:
                position += 1
                continue
            while length < min(self.end - position, 65):
                floor = length if distance <= 4 and length != 4 else length - 1
                later, offset = probe(position + 1, floor, True)
                if not offset or later < length or 4 * (later - length) + distance.bit_length() <= offset.bit_length() + 2:
                    break
                position += 1
                length, distance = later, offset
            tokens.append([position, length, distance])
            position += length
        counts['matches'] = len(tokens)
        return tokens, counts


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('inventory', type=Path)
    cli.add_argument('verified', type=Path)
    args = cli.parse_args()
    dir = Path(__file__).resolve().parent
    reference = runpy.run_path(str(dir / 'medium-reference-cost.py'))
    encode = runpy.run_path(str(dir / 'short-encoding-cost.py'))['encode_cost']
    baseline = json.loads(args.verified.read_bytes())
    cases = ('prefix-natural-4096', 'prefix-natural-8192')
    variants = tuple(product((1, 2, 3, 4, 6, 8, 12), (2, 4, 6, 8, 12, 16), (1, 2, 3, 4), (False, True), (0, 4)))
    report = {}
    for case in json.loads(args.inventory.read_bytes()):
        name = case['name']
        if name not in cases:
            continue
        source = Path(case['input']).read_bytes()
        history = History(source)
        original, work = reference['parse'](source, True)
        reference_bytes = baseline[name]['libdeflate']['bytes']
        assert (sum(encode(source, original)) + 7) // 8 == reference_bytes
        columns = ('short', 'shifted', 'shift', 'adaptive', 'rescue')
        trials = []
        for spec in variants:
            if spec[2] == 1 and spec[3]:
                continue
            tokens, counts = history.plan(reference['initial_floor'](source), *spec)
            size = (sum(encode(source, tokens)) + 7) // 8
            visits = counts['direct'] + counts['shifted'] + counts['rescued']
            result = {
                **dict(zip(columns, spec, strict=True)), 'bytes': size, 'identical_tokens': tokens == original,
                'size_pass': size < reference_bytes or tokens == original, 'visits': visits, 'work': counts,
            }
            trials.append(result)
        report[name] = {'reference_bytes': reference_bytes, 'reference_work': work, 'trials': trials}
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
