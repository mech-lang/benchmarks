"""Measure the size and admission counts of delayed short matches."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from subprocess import run


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('fixtures', type=Path)
    cli.add_argument('corpus', type=Path)
    cli.add_argument('modes', nargs='+')
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    ev = lab.parent / 'benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1'
    verify = run_path(str(ev / 'fixture-parity/measure.py'))['verify']
    actors = {'libdeflate': lab / 'libdeflate',
              'shallow': root / 'shared-history-packets/paired3/worker',
              **{name: stage / name / 'worker' for name in args.modes}}
    reference = json.loads((root / 'shared-history-packets/coverage.json').read_text())
    manifest = (args.corpus / 'corpus.json').read_bytes()
    manifest_pin = sha256(manifest).hexdigest()
    assert manifest_pin == reference['corpus_sha256']
    prefix = stage / 'empty-prefix'
    prefix.write_bytes(b'')
    cases = [{
        'name': name, 'input': str(args.corpus / name), 'prefix': str(prefix),
        'prefix_bytes': 0, 'capacity': 0, 'input_bytes': row['bytes'], 'input_sha256': row['sha256'],
    } for name, row in json.loads(manifest)['files'].items()]
    fixture_data = args.fixtures.read_bytes()
    fixtures = json.loads(fixture_data)
    assert len(fixtures) == 81 and len(cases) == 12

    sizes = {}
    meter = {}
    totals = Counter()
    recovered_totals = {name: Counter() for name in args.modes}
    chosen_profile = {name: stage / f'{name}-census/worker' for name in args.modes}
    chosen_profile = {name: path for name, path in chosen_profile.items() if path.is_file()}
    for case in cases:
        name = case['name']
        streams = sizes[name] = verify(case, actors)
        assert streams['libdeflate'] == reference['streams'][name]['libdeflate']
        assert streams['shallow'] == reference['streams'][name]['paired3']
        meter[name] = {}
        for mode, worker in chosen_profile.items():
            result = run([worker, case['input'], prefix, '0', '--verify'],
                         capture_output=True, check=True)
            output = result.stdout
            assert streams[mode] == {'sha256': sha256(output).hexdigest(), 'bytes': len(output)}
            rows = [line for line in result.stderr.splitlines() if line.startswith(b'literal-copy-count ')]
            assert len(rows) == 1
            proposed, selected, bytes_replaced = map(int, rows[0].split()[1:])
            assert proposed >= selected and 3 * selected <= bytes_replaced <= 8 * selected
            record = {'proposed': proposed, 'selected': selected, 'literal_bytes_replaced': bytes_replaced}
            meter[name][mode] = record
            recovered_totals[mode].update(record)
        bytes_per_mode = {role: row['bytes'] for role, row in streams.items()}
        totals.update(bytes_per_mode)
        print(name, bytes_per_mode, meter[name], flush=True)

    fixtures_verified = {case['name']: verify(case, actors) for case in fixtures}
    assert len(sizes) == 12 and len(fixtures_verified) == 81
    result = {
        'fixture_index_sha256': sha256(fixture_data).hexdigest(), 'corpus_sha256': manifest_pin,
        'worker_sha256': {role: sha256(path.read_bytes()).hexdigest() for role, path in actors.items()},
        'census_worker_sha256': {role: sha256(path.read_bytes()).hexdigest()
                                 for role, path in chosen_profile.items()},
        'silesia': sizes, 'fixtures': fixtures_verified, 'census': meter,
        'size_totals': dict(totals), 'census_totals': {role: dict(rows) for role, rows in recovered_totals.items()},
    }
    (stage / ('verified-' + '-'.join(args.modes) + '.json')).write_text(json.dumps(result, indent=2) + '\n')
    print(result['size_totals'], result['census_totals'], flush=True)


if __name__ == '__main__':
    main()
