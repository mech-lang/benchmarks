"""Compare all fixture and Silesia streams with the pinned worker."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('fixtures', type=Path)
    cli.add_argument('corpus', type=Path)
    cli.add_argument('workers', nargs='*', default=['distance', 'prefix', 'short'])
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    lab = stage.parent.parent
    evidence = lab.parent / 'benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1'
    verify = run_path(str(evidence / 'fixture-parity/measure.py'))['verify']
    actors = {'pinned': lab / 'libdeflate'}
    actors.update({name: stage / name / 'worker' for name in args.workers})
    pins = {name: sha256(worker.read_bytes()).hexdigest() for name, worker in actors.items()}
    assert pins['pinned'] == '78ccba55bb270d35faf6364495ef047e12d172c68727da918114e7d3c1b98da8'
    fixture_bytes = args.fixtures.read_bytes()
    fixtures = json.loads(fixture_bytes)
    assert len(fixtures) == 81
    corpus_bytes = (args.corpus / 'corpus.json').read_bytes()
    assert sha256(corpus_bytes).hexdigest() == '43a4bd756c15eb336f7adba9d0b3a3764efbc8d3cd6ab91d505f3827a03aad67'
    files = json.loads(corpus_bytes)['files']
    assert len(files) == 12
    prefix = stage / 'empty-prefix'
    prefix.write_bytes(b'')
    cases = [{'name': name, 'input': str(args.corpus / name), 'prefix': str(prefix),
              'prefix_bytes': 0, 'capacity': 0, 'input_bytes': info['bytes'], 'input_sha256': info['sha256']}
             for name, info in files.items()]
    records = {'worker_sha256': pins,
               'fixture_index_sha256': sha256(fixture_bytes).hexdigest(),
               'corpus_sha256': sha256(corpus_bytes).hexdigest(), 'streams': {}}
    for name, dataset in (('fixtures', fixtures), ('silesia', cases)):
        rows = {}
        for case in dataset:
            streams = verify(case, actors)
            assert all(value == streams['pinned'] for value in streams.values()), (case['name'], streams)
            rows[case['name']] = streams
        records['streams'][name] = rows
        print(f'{name}: verified {len(rows)} streams and destination prefixes', flush=True)
    (stage / ('streams-' + '-'.join(args.workers) + '.json')).write_text(json.dumps(records, indent=2) + '\n')


if __name__ == '__main__':
    main()
