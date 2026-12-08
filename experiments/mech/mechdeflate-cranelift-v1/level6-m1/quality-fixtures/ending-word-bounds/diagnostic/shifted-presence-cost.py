"""Bound the ordinary match chain with the latest indexed ending word."""

from argparse import ArgumentParser
from itertools import product
import json
from pathlib import Path
import runpy


def plan(history, minimum, policy):
    floor_min, gap, maximum_shift, skip_middle = policy
    counts = dict.fromkeys(('visits', 'reads', 'head_checks', 'empty_prefixes', 'older_only', 'early_exits'), 0)
    tokens = []

    def probe(position, floor, early):
        available = history.end - position
        nice = min(available, 65)
        best, distance = floor, 0
        budget = 35 if early else 17
        node = history.links[position]

        def projection(node, best):
            shift = min(maximum_shift, best - 3)
            if best < floor_min or position - node < gap or available < 4 + shift:
                return 0, -1
            counts['head_checks'] += 1
            recent = history.shifted_head(position, shift)
            counts['empty_prefixes'] += recent == -1
            return shift, recent - shift

        shift, last_possible = projection(node, best) if node >= 0 and best < nice else (0, -1)
        skip = skip_middle is True or (skip_middle == 'head' and node < position - shift)
        while node >= 0 and budget and best < nice:
            counts['visits'] += 1
            if shift and node < position - shift:
                if last_possible < 0:
                    counts['early_exits'] += 1
                    break
                if skip and node > last_possible:
                    counts['older_only'] += 1
                    node = history.links[node]
                    budget -= 1
                    continue
            counts['reads'] += 1
            length = history.width(position, node)
            if length > best:
                best, distance = length, position - node
                if best < nice and budget > 1:
                    older = history.links[node]
                    if older >= 0:
                        new_shift, new_limit = projection(older, best)
                        if new_shift:
                            shift, last_possible = new_shift, new_limit
                            skip = skip_middle is True or (skip_middle == 'head' and older < position - shift)
            node = history.links[node]
            budget -= 1
        return best, distance

    position = 0
    while history.end - position >= 5:
        length, distance = probe(position, minimum - 1, True)
        if not distance:
            position += 1
            continue
        while length < min(history.end - position, 65):
            floor = length if distance <= 4 and length != 4 else length - 1
            next_length, next_distance = probe(position + 1, floor, False)
            if not next_distance or next_length < length or 4 * (next_length - length) + distance.bit_length() <= next_distance.bit_length() + 2:
                break
            position += 1
            length, distance = next_length, next_distance
        tokens.append([position, length, distance])
        position += length
    return tokens, counts


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('inventory', type=Path)
    args = cli.parse_args()
    here = Path(__file__).resolve().parent
    history = runpy.run_path(str(here / 'shifted-chain-cost.py'))['History']
    reference = runpy.run_path(str(here / 'medium-reference-cost.py'))
    profiles = tuple(product((4, 5, 6, 8, 12), (0, 2, 4, 16, 32), (1, 2, 4, 12, 61), (False, True)))
    report = {}
    for case in json.loads(args.inventory.read_text()):
        name = case['name']
        if not 2048 < case['input_bytes'] < 10000:
            continue
        data = Path(case['input']).read_bytes()
        indexed = history(data)
        tokens, baseline = reference['parse'](data, True)
        floor = reference['initial_floor'](data)
        rows = []
        for spec in profiles:
            planned, work = plan(indexed, floor, spec)
            assert planned == tokens, (name, spec)
            rows.append({'options': spec, **work})
        report[name] = {'reference': baseline, 'cases': rows}
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
