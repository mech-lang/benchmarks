"""Verify and archive the tail-loop screens paired with the qualified worker."""
from hashlib import sha256
import gzip
from itertools import permutations
import json
from pathlib import Path
from shutil import copyfile
from statistics import mean
import tarfile


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


stage = Path(__file__).resolve().parent
root = stage.parent
report = Path(read(stage / 'starting-qualification.json')['qualified_report'])
out = report.parent.parent / stage.name
variants = {
    'tail-only': 'verified-fused-group-separate-tail-tail-only.json',
    'tail-scan-outlined': 'verified-tail-scan-outlined.json',
}
roles = ('candidate', 'parity', 'libdeflate')
orders = sorted(permutations(roles))
summary, raw = {}, {}
for variant, receipt in variants.items():
    verification = read(stage / receipt)
    assert len(verification['fixtures']) == 81 and len(verification['silesia']) == 12
    assert sum(row['incumbent'] == row['libdeflate'] for row in verification['fixtures'].values()) == 74
    assert sum(row['incumbent']['bytes'] < row['libdeflate']['bytes']
               for row in verification['fixtures'].values()) == 7
    assert all(row[variant] == row['incumbent'] for row in verification['fixtures'].values())
    assert sum(row['streams']['libdeflate']['bytes'] for row in verification['silesia'].values()) == 67509984
    assert all(row['streams'][variant] == row['streams']['incumbent'] == row['streams']['libdeflate']
               for row in verification['silesia'].values())

    folder = stage / f'{variant}-versus-qualified'
    timing = {item: read(folder / f'{item}.json') for item in ('pins', 'verified', 'forward', 'reverse')}
    expected = {role: verification['worker_sha256'][name] for role, name in
                zip(roles, (variant, 'incumbent', 'libdeflate'), strict=True)}
    assert timing['pins']['actor_sha256'] == expected
    assert digest(Path(read(stage / 'starting-qualification.json')['worker'])) == expected['parity']
    assert timing['pins']['corpus_sha256'] == verification['corpus_sha256']
    assert timing['pins']['cycles'] == 1
    assert len(timing['verified']) == 5
    for name, streams in timing['verified'].items():
        assert all(streams[role] == verification['silesia'][name]['streams']['libdeflate'] for role in roles)
    directions = {}
    for direction in ('forward', 'reverse'):
        rows = timing[direction]
        assert rows.keys() == timing['verified'].keys()
        for row in rows.values():
            assert sorted(tuple(block['order']) for block in row['blocks']) == orders
        directions[direction] = {role: sum(row['median_ns_per_call'][role] for row in rows.values()) / 1e9
                                 for role in roles}
    totals = {role: mean(row[role] for row in directions.values()) for role in roles}
    pins = read(stage / variant / 'build-pins.json')
    assert pins['worker'] == expected['candidate']
    for key, filename in (('source', 'fragment.mec'), ('canonical', 'program.mecb'),
                          ('settings', 'compiler.mcfg'), ('program', 'native/program.o'), ('worker', 'worker')):
        assert digest(stage / variant / filename) == pins[key]
    summary[variant] = {
        'seconds': {**directions, 'mean': totals},
        'candidate_over_mech': totals['candidate'] / totals['parity'],
        'candidate_over_libdeflate': totals['candidate'] / totals['libdeflate'],
        'build_pins': pins,
    }
    raw[variant] = {'verification': verification, 'timing': timing}
(out / 'direct-scan-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
with gzip.open(out / 'direct-scan-observations.json.gz', 'wt', compresslevel=1) as handle:
    json.dump(raw, handle)
with tarfile.open(out / 'scan-inputs.tar.gz', 'w:gz', compresslevel=1, dereference=True) as archive:
    folder = stage / 'tail-scan-outlined'
    for name in ('fragment.mec', 'compiler.mcfg', 'program.mecb', 'build-pins.json', 'regions.json'):
        archive.add(folder / name, arcname=f'{folder.name}/{name}')
for name in ('archive-direct.py', 'outline-scan.py'):
    copyfile(stage / name, out / name)
copyfile(stage / 'regional-layout/tail-only-scan-boundaries.json', out / 'tail-only-scan-boundaries.json')
for variant, result in summary.items():
    print(variant, result['seconds'], f"{(result['candidate_over_mech'] - 1) * 100:+.4f}%")
