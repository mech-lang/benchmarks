"""Measure a frozen Level 6 candidate on the 12-file Silesia holdout."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from statistics import geometric_mean

from measure import measure, verify


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument('corpus', type=Path, help='Silesia directory including corpus.json')
    parser.add_argument('output', type=Path, help='New directory for correctness and timing records')
    parser.add_argument('--candidate', required=True, type=Path)
    parser.add_argument('--libdeflate', required=True, type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("the measurement checks require Python assertions to be enabled")

    corpus = args.corpus.resolve()
    path = args.output.resolve()
    actors = {'candidate': args.candidate.resolve(), 'libdeflate': args.libdeflate.resolve()}
    corpus_data = (corpus / 'corpus.json').read_bytes()
    corpus_hash = sha256(corpus_data).hexdigest()
    assert corpus_hash == '43a4bd756c15eb336f7adba9d0b3a3764efbc8d3cd6ab91d505f3827a03aad67'
    files = json.loads(corpus_data)['files']
    assert len(files) == 12
    path.mkdir()
    empty = path / 'empty-prefix'
    empty.write_bytes(b'')
    cases = [
        {
            'name': name, 'input': str(corpus / name),
            'input_bytes': pins['bytes'], 'input_sha256': pins['sha256'],
            'prefix': str(empty), 'prefix_bytes': 0, 'capacity': 0,
        }
        for name, pins in files.items()
    ]

    def save(name, data):
        (path / f'{name}.json').write_text(json.dumps(data, indent=2) + '\n')

    cycles = 3
    save('pins', {
        'level': 6, 'corpus_sha256': corpus_hash, 'cycles': cycles,
        'actor_sha256': {name: sha256(binary.read_bytes()).hexdigest() for name, binary in actors.items()},
        'inputs': {name: {'bytes': pins['bytes'], 'sha256': pins['sha256']} for name, pins in files.items()},
    })
    verified = {}
    for case in cases:
        verified[case['name']] = verify(case, actors)
        print('verified', case['name'], flush=True)
    save('verified', verified)
    result = {}
    for direction, sequence in [('forward', cases), ('reverse', list(reversed(cases)))]:
        result[direction] = {}
        for i, case in enumerate(sequence):
            name = case['name']
            row = measure(i, case, actors, verified[name], direction, cycles)
            result[direction][name] = row
            millis = {actor: round(ns / 1e6, 3) for actor, ns in row['median_ns_per_call'].items()}
            ratio = row['paired_time_over_libdeflate']['candidate']
            print(direction, name, millis, round(ratio, 5), flush=True)
            save(direction, result[direction])

    rows = {}
    for name in files:
        directions = {direction: table[name] for direction, table in result.items()}
        ratios = {direction: row['paired_time_over_libdeflate']['candidate']
                  for direction, row in directions.items()}
        medians = {f'{actor}_median_ms': {
            direction: row['median_ns_per_call'][actor] / 1e6 for direction, row in directions.items()
        } for actor in actors}
        rows[name] = {
            'pooled': geometric_mean(ratios.values()), **ratios, **medians,
            'bytes': {actor: verified[name][actor]['bytes'] for actor in actors},
        }

    summary = {
        'measurement': 'Fresh encoder call on preloaded input via the same thin fixture host',
        'wins_in_both_directions': [name for name, row in rows.items()
                                    if all(row[direction] <= 1 for direction in result)],
        'sum_mean_of_direction_medians_seconds': {
            actor: sum(sum(row[f'{actor}_median_ms'].values()) / 2000 for row in rows.values())
            for actor in actors
        },
        'total_compressed_bytes': {actor: sum(row['bytes'][actor] for row in rows.values()) for actor in actors},
        'per_file': rows,
    }
    save('summary', summary)
    print('holdout wins', len(summary['wins_in_both_directions']), '/', len(rows), flush=True)


if __name__ == '__main__':
    main()
