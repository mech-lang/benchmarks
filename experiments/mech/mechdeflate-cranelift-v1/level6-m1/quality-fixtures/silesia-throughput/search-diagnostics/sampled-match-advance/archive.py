"""Collect exact-stream verification, paired timing blocks and rebuild pins."""

from hashlib import sha256
import gzip
import json
from pathlib import Path
from shutil import copyfile
from statistics import mean
import tarfile


def loaded(path):
    return json.loads(path.read_text())


def main():
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    verified = loaded(stage / 'verified-sample-time-flow-blend.json')
    qualified = loaded(stage / 'starting-qualification.json')
    out = lab.parent / ('benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1/'
                         'quality-fixtures/silesia-throughput/search-diagnostics/sampled-match-advance')
    variants = ('sample-time', 'flow-blend')
    both = ('incumbent', *variants)
    silesia, fixtures = verified['silesia'], verified['fixtures']
    assert len(silesia) == 12 and len(fixtures) == 81
    assert all(data['streams'][variant] == data['streams']['libdeflate']
               for data in silesia.values() for variant in both)
    assert all(data[variant] == data['incumbent']
               for data in fixtures.values() for variant in variants)
    exact = sum(row['incumbent'] == row['libdeflate'] for row in fixtures.values())
    smaller = sum(row['incumbent']['bytes'] < row['libdeflate']['bytes'] for row in fixtures.values())
    assert (exact, smaller) == (74, 7)
    total_bytes = sum(row['streams']['libdeflate']['bytes'] for row in silesia.values())

    roles = ('candidate', 'parity', 'libdeflate')
    builds = {}
    raw = {}
    for variant in variants:
        names = ('forward', 'reverse', 'verified', 'pins')
        timing = {name: loaded(stage / f'{variant}-timing' / f'{name}.json') for name in names}
        expected = {role: verified['worker_sha256'][name] for role, name in
                    zip(roles, (variant, 'incumbent', 'libdeflate'), strict=True)}
        assert timing['pins']['actor_sha256'] == expected
        records = timing['verified']
        assert len(records) == 5
        assert all(row['candidate'] == row['parity'] == row['libdeflate'] == silesia[name]['streams']['libdeflate']
                   for name, row in records.items())
        totals = {}
        for direction in ('forward', 'reverse'):
            rows = timing[direction]
            assert rows.keys() == records.keys()
            assert all(len(row['blocks']) == 6 for row in rows.values())
            totals[direction] = {
                role: sum(row['median_ns_per_call'][role] for row in rows.values()) / 1_000_000_000
                for role in roles
            }
        aggregate = {role: mean(row[role] for row in totals.values()) for role in roles}
        pins = loaded(stage / variant / 'build-pins.json')
        assert pins['worker'] == expected['candidate']
        for identity, source in (
            ('source', 'fragment.mec'), ('canonical', 'program.mecb'),
            ('settings', 'compiler.mcfg'), ('program', 'native/program.o'), ('worker', 'worker'),
        ):
            assert sha256((stage / variant / source).read_bytes()).hexdigest() == pins[identity]
        builds[variant] = {
            'screened_inputs': list(records),
            'seconds': {**totals, 'mean': aggregate},
            'mech_over_libdeflate': aggregate['candidate'] / aggregate['libdeflate'],
            'variant_over_incumbent': aggregate['candidate'] / aggregate['parity'],
            'build_pins': pins,
        }
        raw[variant] = timing

    summary = {
        'corpus_sha256': verified['corpus_sha256'],
        'fixture_index_sha256': verified['fixture_index_sha256'],
        'fixture_streams_matching_libdeflate': exact,
        'fixture_streams_smaller_than_libdeflate': smaller,
        'silesia_streams_matching_libdeflate': len(silesia),
        'silesia_bytes': total_bytes,
        'qualified_reference_seconds': qualified['candidate_seconds'],
        'target_seconds': qualified['target_seconds'],
        'builds': builds,
    }
    out.mkdir()
    (out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    with gzip.open(out / 'observations.json.gz', 'wt', compresslevel=1) as handle:
        json.dump({'verification': verified, 'timings': raw}, handle)
    with tarfile.open(out / 'sources.tar.gz', 'w:gz', compresslevel=1, dereference=True) as archive:
        for variant in variants:
            for name in ('fragment.mec', 'compiler.mcfg', 'program.mecb', 'build-pins.json'):
                archive.add(stage / variant / name, arcname=f'{variant}/{name}')
    for name in ('emit.py', 'make-weights.py', 'add-flow.py', 'prepare-reference.py', 'source-build.json', 'profile-pc.py', 'verify.py', 'archive.py', 'starting-qualification.json', 'weights-summary.json'):
        copyfile(stage / name, out / name)
    with tarfile.open(out / 'profiles.tar.gz', 'w:gz', compresslevel=1) as archive:
        for variant in variants:
            archive.add(stage / f'{variant}.json', arcname=f'{variant}.json')
        mapping = stage / 'capture/mapping/native-vcode.asm'
        archive.add(mapping, arcname='native-vcode.asm')
        for file in sorted((stage / 'mech').glob('*.sample.txt')):
            archive.add(file, arcname=f'samples/{file.name}')
        archive.add(stage / 'mech/pins.json', arcname='samples/pins.json')
        archive.add(stage / 'capture/build-pins.json', arcname='capture-build-pins.json')
    print(out)


if __name__ == '__main__':
    main()
