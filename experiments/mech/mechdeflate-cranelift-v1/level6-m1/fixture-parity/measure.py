"""Counterbalanced L6 discovery on the named fixture suite."""

from argparse import ArgumentParser
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from statistics import geometric_mean, mean, median
from subprocess import PIPE, Popen, check_output
import zlib


def fixture_args(case):
    return [case['input'], case['prefix'], str(case['capacity'])]


def verify(case, actors):
    raw = Path(case['input']).read_bytes()
    prefix = Path(case['prefix']).read_bytes()
    assert len(raw) == case['input_bytes'] and sha256(raw).hexdigest() == case['input_sha256']
    assert len(prefix) == case['prefix_bytes']
    verified = {}
    for actor, binary in actors.items():
        output = check_output([binary, *fixture_args(case), '--verify'])
        assert output.startswith(prefix), (case['name'], actor)
        stream = output[len(prefix):]
        decoder = zlib.decompressobj(-15)
        assert decoder.decompress(stream) + decoder.flush() == raw, (case['name'], actor)
        assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail, (case['name'], actor)
        verified[actor] = {'bytes': len(stream), 'sha256': sha256(stream).hexdigest()}
    return verified


def measure(index, case, actors, verified, direction, cycles):
    names = list(actors)
    if direction == 'reverse':
        names.reverse()
    orders = list(permutations(names))
    offset = index % len(orders)
    orders = orders[offset:] + orders[:offset]
    calls = min(512, max(1, 262144 // max(1, case['input_bytes'])))
    workers = {}
    try:
        for actor in names:
            workers[actor] = Popen([actors[actor], *fixture_args(case)], stdin=PIPE, stdout=PIPE)
            assert workers[actor].stdout.readline() == b'READY\n', (case['name'], actor)

        def sample(actor):
            worker = workers[actor]
            worker.stdin.write(f'{calls}\n'.encode())
            worker.stdin.flush()
            elapsed, length = map(int, worker.stdout.readline().split())
            assert elapsed > 0 and length == case['prefix_bytes'] + verified[actor]['bytes']
            return elapsed

        warmup = {name: sample(name) for name in orders[0]}
        blocks = [{'order': order, 'ns': {name: sample(name) for name in order}} for order in orders * cycles]
        for worker in workers.values():
            worker.stdin.write(b'0\n')
            worker.stdin.flush()
            assert worker.wait() == 0
    finally:
        for worker in workers.values():
            if worker.poll() is None:
                worker.kill()
                worker.wait()
            worker.stdin.close()
            worker.stdout.close()
    return {
        'calls_per_block': calls, 'warmup_ns': warmup, 'blocks': blocks,
        'median_ns_per_call': {name: median(b['ns'][name] for b in blocks) / calls for name in names},
        'paired_time_over_libdeflate': {name: geometric_mean(b['ns'][name] / b['ns']['libdeflate'] for b in blocks) for name in names},
    }


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument('fixture_index', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--actor', action='append', default=[], required=True)
    parser.add_argument('--cycles', type=int, default=4)
    parser.add_argument('--focus', nargs='+')
    args = parser.parse_args()
    actors = {label: Path(path).resolve() for label, path in (a.split('=', 1) for a in args.actor)}
    assert 'libdeflate' in actors and len(actors) > 1 and args.cycles > 0
    fixture_data = args.fixture_index.read_bytes()
    cases = json.loads(fixture_data)
    assert len(cases) == len(set(case['name'] for case in cases)) == 81
    selected = args.focus or [case['name'] for case in cases]
    assert set(selected) <= {case['name'] for case in cases}
    args.output.mkdir()

    def save(name, data):
        (args.output / name).write_text(json.dumps(data, indent=2) + '\n')

    save('pins.json', {'level': 6, 'fixture_inventory_sha256': sha256(fixture_data).hexdigest(), 'actor_sha256': {
        name: sha256(path.read_bytes()).hexdigest() for name, path in actors.items()}, 'cycles': args.cycles})
    verified = {case['name']: verify(case, actors) for case in cases if case['name'] in selected}
    save('verified.json', verified)
    results = {}
    for direction in ('forward', 'reverse'):
        rows = results[direction] = {}
        sequence = list(enumerate(cases))
        for index, case in sequence if direction == 'forward' else reversed(sequence):
            name = case['name']
            if name not in verified:
                continue
            row = rows[name] = measure(index, case, actors, verified[name], direction, args.cycles)
            print(direction, name, {k: round(v, 4) for k, v in row['paired_time_over_libdeflate'].items()}, flush=True)
        save(f'{direction}.json', rows)
    summary = {}
    for actor in actors:
        if actor == 'libdeflate':
            continue
        ratios = {name: geometric_mean(results[d][name]['paired_time_over_libdeflate'][actor] for d in results) for name in verified}
        both = [name for name in verified if all(results[d][name]['paired_time_over_libdeflate'][actor] <= 1 for d in results)]
        summary[actor] = {'cases': len(verified), 'wins_both_directions': both,
                          'average_positive_margin_percent': 100 * mean(max(0, r - 1) for r in ratios.values()),
                          'geomean_time_over_libdeflate': geometric_mean(ratios.values()),
                          'compressed_bytes': sum(row[actor]['bytes'] for row in verified.values()),
                          'libdeflate_bytes': sum(row['libdeflate']['bytes'] for row in verified.values()), 'time_ratios': ratios}
    save('summary.json', summary)


if __name__ == '__main__':
    main()
