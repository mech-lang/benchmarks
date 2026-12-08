"""Screen refills that avoid looking up a prior head for copied positions."""

from argparse import ArgumentParser
from itertools import product
import json
from pathlib import Path
import runpy


def plan(history, minimum, keep_tail, distance_limit, mode, keep_first):
    links = history.links.copy()
    tokens = []
    visits = head_checks = removed = redirected = refill = 0

    def probe(position, floor, early):
        nonlocal visits, head_checks
        available = history.end - position
        if available < 5:
            return floor, 0
        nice = min(65, available)
        attempts = 35 if early else 17
        best, distance = floor, 0
        node = history.links[position]
        checked = -1
        cut = -1
        while node >= 0 and attempts and best < nice:
            if best > 3 and best != checked:
                tail = best - 3
                seen = history.shifted_head(position, tail)
                head_checks += 1
                checked = best
                cut = position - tail - 1 if seen < tail else -1
            if node <= cut:
                break
            visits += 1
            length = history.width(position, node)
            if length > best:
                best, distance = length, position - node
            node = links[node]
            attempts -= 1
        return best, distance

    position = 0
    while history.end - position >= 5:
        length, distance = probe(position, minimum - 1, True)
        if not distance:
            position += 1
            continue
        while length < min(history.end - position, 65):
            floor = length if distance <= 4 and length != 4 else length - 1
            taken, offset = probe(position + 1, floor, False)
            if not offset or taken < length or 4 * (taken - length) + distance.bit_length() <= offset.bit_length() + 2:
                break
            position += 1
            length, distance = taken, offset
        tokens.append([position, length, distance])
        stop = position + length
        if history.end - stop >= 5:
            start = position + 1 + int(length < min(history.end - position, 65))
            refill += stop - start
            if distance <= distance_limit:
                for at in range(start + keep_first, stop - keep_tail + 1):
                    if mode == 'stop':
                        removed += 1
                        links[at] = -1
                    else:
                        earlier = at - distance
                        if earlier > 0:
                            assert history.slots[earlier] == history.slots[at]
                            redirected += 1
                            links[at] = earlier
        position = stop
    return tokens, {'visits': visits, 'head_checks': head_checks, 'removed': removed,
                    'redirected': redirected, 'refill': refill, 'matches': len(tokens)}


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument('inventory', type=Path)
    args = cli.parse_args()
    directory = Path(__file__).resolve().parent
    history = runpy.run_path(str(directory / 'shifted-chain-cost.py'))['History']
    baseline = runpy.run_path(str(directory / 'medium-reference-cost.py'))
    encode = runpy.run_path(str(directory / 'short-encoding-cost.py'))['encode_cost']
    profiles = tuple(product((4, 5, 6, 8, 12, 16, 24), (4, 16, 64, 256, 1024, 10000), ('stop', 'source'), (0, 1, 3)))
    report = {}
    for case in json.loads(args.inventory.read_text()):
        name = case['name']
        if name not in ('prefix-natural-4096', 'prefix-natural-8192'):
            continue
        data = Path(case['input']).read_bytes()
        indexed = history(data)
        original, _ = baseline['parse'](data, True)
        minimum = baseline['initial_floor'](data)
        exact, base = plan(indexed, minimum, 4, 0, 'stop', 0)
        assert original == exact
        original_size = (sum(encode(data, original)) + 7) // 8
        rows = []
        for spec in profiles:
            tokens, work = plan(indexed, minimum, *spec)
            size = (sum(encode(data, tokens)) + 7) // 8
            rows.append({'options': spec, 'bytes': size, 'size_pass': size < original_size or tokens == original, **work})
        report[name] = {'reference_bytes': original_size, 'baseline': base, 'trials': rows}
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
