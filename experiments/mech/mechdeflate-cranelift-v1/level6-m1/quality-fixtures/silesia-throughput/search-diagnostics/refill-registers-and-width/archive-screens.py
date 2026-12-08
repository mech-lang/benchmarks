"""Archive the isolated refill comparisons and their profiling evidence."""
from hashlib import sha256
import gzip
import json
from pathlib import Path
from shutil import copyfile
from statistics import geometric_mean
import tarfile


def load(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def median_totals(rows):
    return {role: sum(row['median_ns_per_call'][role] for row in rows.values()) / 1e9
            for role in ('candidate', 'parity', 'libdeflate')}


def main():
    stage = Path(__file__).resolve().parent
    root = stage.parent
    short = root / 'short-numeric-phase'
    hot = root / 'hot-output-appends'
    pins = load(short / 'starting-qualification.json')
    report = Path(pins['qualified_report']).parent.parent / 'refill-registers-and-width'
    report.mkdir(exist_ok=True)
    profile = root / 'full-match-profile'
    observations = {}
    scores = {}
    native_files = {
        'build-replay.py': stage / 'build-replay.py',
        'short-replay.rs': stage / 'short-replay.rs',
        'walking-helper.clif': root / 'linear-history-refill/walking-helper.clif',
        'original-kernel.bin': root / 'linear-history-refill/walking-helper-native/region.bin',
        'original-flags.txt': stage / 'original-flags.txt',
        'caller-register-flags.txt': stage / 'caller-register-flags.txt',
        'pair-refill-groups.py': stage / 'pair-refill-groups.py',
        'paired-groups-transform.json': stage / 'paired-groups-transform.json',
        'link-and-screen.sh': stage / 'link-and-screen.sh',
        'link-only.sh': hot / 'link-only.sh',
        'check-kernel-only.py': stage / 'check-kernel-only.py',
    }
    control = short / 'both-full-probes'
    control_hashes = {name: digest(control / filename)
                      for name, filename in (('object', 'program.o'), ('worker', 'worker'))}
    for variant, native in (('caller-registers', 'caller-registers-native'),
                            ('paired-groups', 'paired-groups-native-v2')):
        mode = f'refill-{variant}'
        artifact = short / mode
        comparison = short / f'{mode}-timing'
        measurements = {d: load(comparison / f'{d}.json') for d in ('forward', 'reverse')}
        identity = load(comparison / 'pins.json')
        exact = load(short / f'verified-{mode}.json')
        clocks = identity['actor_sha256']
        assert clocks['parity'] == control_hashes['worker']
        assert clocks['candidate'] == digest(artifact / 'worker') == exact['worker_sha256'][mode]
        assert clocks['libdeflate'] == exact['worker_sha256']['libdeflate']
        corpus = exact['silesia']
        fixtures = exact['fixtures']
        assert len(corpus) == 12 and len(fixtures) == 81
        assert all(row['streams'][mode] == row['streams']['libdeflate'] for row in corpus.values())
        assert sum(row['streams'][mode]['bytes'] for row in corpus.values()) == 67_509_984
        assert all(row[mode] == row['incumbent'] for row in fixtures.values())
        assert sum(row[mode] == row['libdeflate'] for row in fixtures.values()) == 74
        assert sum(row[mode]['bytes'] < row['libdeflate']['bytes'] for row in fixtures.values()) == 7
        for rows in measurements.values():
            assert set(rows) == {'dickens', 'reymont', 'webster', 'xml'}
            assert all(len(row['blocks']) == 6 for row in rows.values())
        proof = load(artifact / 'kernel-check.json')
        witness = load(stage / f'{variant}-witness/result.json')
        kernel = stage / native / 'region.bin'
        assert digest(kernel) == proof['kernel_sha256'] == witness['code_sha256']
        assert (stage / native / 'region.relocs').stat().st_size == 0
        observations[variant] = {'measurements': measurements, 'stream_checks': exact,
                                 'timed_streams': load(comparison / 'verified.json')}
        scores[variant] = {
            'mode': mode, 'timing_pins': identity, 'object': digest(artifact / 'program.o'),
            'kernel_bytes': kernel.stat().st_size, 'kernel_proof': proof, 'refill_witness': witness,
            'totals_seconds': {way: median_totals(rows) for way, rows in measurements.items()},
            'time_ratios': {way: {
                name: {role: geometric_mean(b['ns']['candidate']/b['ns'][role] for b in row['blocks'])
                       for role in ('libdeflate', 'parity')}
                for name, row in rows.items()
            } for way, rows in measurements.items()},
        }
        native_files[f'{variant}/kernel-check.json'] = artifact / 'kernel-check.json'
        native_files[f'{variant}/object-report.json'] = (hot / mode) / 'object-report.json'
        native_files[f'{variant}/result.json'] = stage / f'{variant}-witness/result.json'
    identities = {name: digest(path) for name, path in native_files.items()}
    with tarfile.open(report / 'native-inputs.tar.gz', 'w:gz', compresslevel=1) as f:
        for name, path in native_files.items():
            f.add(path, name)
    with gzip.open(report / 'observations.json.gz', 'wt', compresslevel=1) as f:
        json.dump(observations, f)
    report_pins = {'parent': control_hashes, 'screen': scores, 'build_inputs': identities}
    (report / 'summary.json').write_text(json.dumps(report_pins,indent=2)+'\n')
    with tarfile.open(report / 'profile-samples.tar.gz', 'w:gz', compresslevel=1) as f:
        for name in ('samples', 'build-pins.json', 'build-profile-host.py', 'sample.py', 'map-profile.py'):
            f.add(profile / name, name)
    with gzip.open(report / 'profile.json.gz', 'wb', compresslevel=1) as f:
        f.write((profile / 'profile-partial.json').read_bytes())
    copyfile(Path(__file__), report / Path(__file__).name)
    print(report)


if __name__ == '__main__':
    main()
