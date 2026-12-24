"""Check the archived build, output, counter and timing records without rerunning the benchmark."""
from collections import Counter
from pathlib import Path
import json
import hashlib
import statistics

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def read(name):
    return json.loads((HERE / name).read_text())


def verify():
    info = read('builds.json')
    builds = info['programs']
    required = {'MECH_CONTROL_EXACT_FLOAT_COMPARE': '0'}
    assert info['required_environment'] == required
    assert info['argument'] == 25_000_000
    assert info['stdout_bytes'] == 254_166_745
    assert info['stdout_sha256'] == '3fcf4f78104c8a65ef210fe1d469f4e473456c791225f2f1f9114f4986aa09fa'
    for name, build in builds.items():
        prior = json.loads((ROOT / build['recipe']).read_text())['programs']['fasta']
        assert build['source_sha256'] == prior['source_sha256']
        assert prior['environment'] == required
        if 'source_path' in build:
            source = (ROOT / build['source_path']).read_bytes()
            assert hashlib.sha256(source).hexdigest() == build['source_sha256']
        else:
            assert prior['binary_sha256'] == build['binary_sha256']
        assert build['floating_work']['divisions'] > 0
        assert build['floating_work']['comparisons'] > 0
    assert builds['combined']['object_sha256'] == builds['compiler']['object_sha256']
    assert builds['compiler']['runtime_revision'] == builds['previous']['runtime_revision']
    assert builds['compiler']['compiler_revision'] == builds['combined']['compiler_revision']
    checks = read('checks.json')
    assert set(checks['verified_builds']) == {'combined', 'compiler', 'long', 'search'}
    assert Counter(c['set'] for c in checks['cases']) == {'corpus': 16, 'differential': 13}
    manifest = ROOT / 'experiments/shared/bounded-corpus-v1/cases/manifest.json'
    assert hashlib.sha256(manifest.read_bytes()).hexdigest() == info['corpus_sha256']
    expected = [c for c in json.loads(manifest.read_text())['cases'] if c['benchmark'] == 'fasta']
    recorded = [c for c in checks['cases'] if c['set'] == 'corpus']
    for actual, case in zip(recorded, expected, strict=True):
        raw = (manifest.parent / case['expected']['path']).read_bytes()
        assert actual['n'] == case['n'] and actual['bytes'] == len(raw)
        assert actual['sha256'] == hashlib.sha256(raw).hexdigest()
    runs = read('runs.json')
    counters = read('counters.json')['observations']
    assert Counter(c['build'] for c in counters) == {'previous': 4, 'compiler': 4, 'combined': 4}
    for c in counters:
        assert c['binary_sha256'] == builds[c['build']]['binary_sha256']
        assert c['stdout_sha256'] == info['stdout_sha256']
        assert c['instructions'] > 0 and c['cycles'] > 0
    prototypes = read('exploration.json')
    digests = {name: b['binary_sha256'] for name, b in builds.items()}
    digests.update({name: b['exe'] for name, b in prototypes['programs'].items()})
    all_samples = [r for rows in [*runs.values(), *prototypes['cohorts'].values()] for r in rows]
    ordered = sorted([*all_samples, *counters], key=lambda row: row['started_utc'])
    assert all(a['finished_utc'] <= b['started_utc'] for a, b in zip(ordered, ordered[1:]))
    for r in all_samples:
        assert r['binary_sha256'] == digests[r['build']]
        assert r['exit_code'] == r['stderr_bytes'] == 0
        assert r['stdout_bytes'] == info['stdout_bytes']
        assert r['stdout_sha256'] == info['stdout_sha256']
        assert r['elapsed_seconds'] > 0
    for m in read('measurements.json'):
        samples = runs[m['cohort']]
        for side in ('before', 'after'):
            selected = [r for r in samples if r['build'] == m[side + '_build']]
            assert sorted(r['round'] for r in selected) == list(range(1, m['samples_per_variant'] + 1))
            assert statistics.median(r['elapsed_seconds'] for r in selected) == m[side + '_seconds']
        assert m['speedup'] == m['before_seconds'] / m['after_seconds']
    print(f"Verified {len(all_samples)} whole-process runs and {len(counters)} separate profiles.")


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without Python optimization so validation assertions are enabled.')
    verify()
