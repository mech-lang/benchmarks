"""Count exact match walks with the pre-indexed predecessor of the ending word."""

from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import runpy


def parse(history, minimum, projection):
    counters = Counter()
    tokens = []

    def probe(position, floor, attempts):
        available = history.end - position
        if available < 5:
            return floor, 0
        counters['probes'] += 1
        nice = min(available, 65)
        node = history.links[position]
        best, distance = floor, 0
        limit = None
        shift = 0
        ending = -1
        while node >= 0 and attempts and best < nice:
            if limit is None:
                shift = best - 3
                limit = position
                if shift > 0 and available >= 8:
                    counters['bound_reads'] += 1
                    if projection == 'live-head':
                        earliest = history.shifted_head(position, shift)
                        if earliest - shift < 0:
                            limit = position - shift
                            early_floor = limit
                        else:
                            early_floor = -1
                    else:
                        ending = history.links[position + shift]
                        if ending - shift < 0:
                            break
                        if projection != 'absence':
                            limit = ending - shift
            if projection == 'live-head' and shift > 0 and available >= 8 and node < early_floor:
                break
            if projection == 'intersect' and shift > 0 and available >= 8:
                while ending > node + shift:
                    ending = history.links[ending]
                    counters['ending_chain_reads'] += 1
                limit = ending - shift
                if limit < 0:
                    break
            allowed = node <= limit or (projection == 'live-head' and shift > 0 and available >= 8)
            if allowed:
                counters['input_comparisons'] += 1
                length = history.width(position, node)
                if length > best:
                    best, distance = length, position - node
                    limit = None
            else:
                counters['skipped_comparisons'] += 1
            attempts -= 1
            if not attempts or best >= nice:
                break
            node = history.links[node]
            counters['prefix_chain_reads'] += 1
        return best, distance

    at = 0
    while history.end - at >= 5:
        length, distance = probe(at, minimum - 1, 35)
        if not distance:
            at += 1
            continue
        while length < min(history.end - at, 65):
            floor = length if distance <= 4 and length != 4 else length - 1
            new_width, new_distance = probe(at + 1, floor, 17)
            if not new_distance or new_width < length or 4 * (new_width - length) + distance.bit_length() <= new_distance.bit_length() + 2:
                break
            at += 1
            length, distance = new_width, new_distance
        tokens.append([at, length, distance])
        at += length
    return tokens, dict(counters)


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('inventory', type=Path)
    args = cli.parse_args()
    here = Path(__file__).resolve().parent
    reference = runpy.run_path(str(here / 'medium-reference-cost.py'))
    dictionary = runpy.run_path(str(here / 'shifted-chain-cost.py'))['History']
    result = {}
    for fixture in json.loads(args.inventory.read_text()):
        if not 2048 < fixture['input_bytes'] < 10000:
            continue
        data = Path(fixture['input']).read_bytes()
        history = dictionary(data)
        expected, reference_work = reference['parse'](data, True)
        minimum = reference['initial_floor'](data)
        results = {}
        for projection in ('live-head', 'absence', 'latest', 'intersect'):
            tokens, counters = parse(history, minimum, projection)
            assert tokens == expected, (fixture['name'], projection, tokens[:5], expected[:5])
            results[projection] = counters
        result[fixture['name']] = {'input_bytes': len(data), 'reference': reference_work, 'plans': results}
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
