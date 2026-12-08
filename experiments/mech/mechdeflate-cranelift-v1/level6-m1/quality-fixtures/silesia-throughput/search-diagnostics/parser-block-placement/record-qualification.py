"""Promote the fully verified, replayed placement build for local comparisons."""
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


stage = Path(__file__).resolve().parent
root = stage.parent
latest = root / 'latest-qualified.json'
prior = read(stage / 'starting-qualification.json')
assert read(latest) == prior
report = Path(prior['qualified_report']).parent.parent / stage.name
summary = read(report / 'summary.json')
pins = summary['build_pins']
replay = read(report / 'replay-hashes.json')
candidate = stage / 'placed'
assert digest(candidate / 'program.o') == pins['placed_object_sha256'] == replay['program']
assert digest(candidate / 'worker') == pins['placed_worker_sha256'] == replay['worker']
full = summary['full']
fixtures, silesia = full['fixtures']['candidate'], full['silesia']['candidate']
assert fixtures['strict_timing_wins'] == {'forward': 81, 'reverse': 81}
assert (fixtures['byte_identical'], fixtures['smaller']) == (74, 7)
assert len(fixtures['wins_both_directions_and_size']) == 81
assert silesia['byte_identical'] == 12
assert silesia['compressed_bytes'] == silesia['libdeflate_compressed_bytes'] == 67_509_984
times = full['silesia_seconds']
assert all(values['candidate'] < values['parity'] for values in times.values())
assert times['pooled']['candidate'] < prior['candidate_seconds']

original = Path(prior['artifact'])
for name in ('fragment.mec', 'program.mecb', 'compiler.mcfg'):
    if not (candidate / name).exists():
        (candidate / name).symlink_to((original / name).resolve())
native = candidate / 'native'
native.mkdir(exist_ok=True)
if not (native / 'program.o').exists():
    (native / 'program.o').symlink_to(candidate / 'program.o')
copyfile(report / 'build-pins.json', candidate / 'build-pins.json')

corpus_report = stage / 'placed-full-silesia'
per_file = {}
for name, row in silesia['fixtures'].items():
    rates = row['time_over_libdeflate']
    medians = row['median_ns_per_call']
    per_file[name] = {
        **rates,
        'candidate_median_ms': {direction: samples['candidate'] / 1e6 for direction, samples in medians.items()},
        'libdeflate_median_ms': {direction: samples['libdeflate'] / 1e6 for direction, samples in medians.items()},
        'bytes': {'candidate': row['stream']['bytes'], 'libdeflate': row['libdeflate_stream']['bytes']},
    }
(corpus_report / 'summary.json').write_text(json.dumps({
    'sum_mean_of_direction_medians_seconds': {role: times['pooled'][role] for role in ('candidate', 'libdeflate')},
    'total_compressed_bytes': {role: 67_509_984 for role in ('candidate', 'libdeflate')},
    'wins_in_both_directions': silesia['wins_both_directions_and_size'],
    'per_file': per_file,
}, indent=2) + '\n')

reference = {
    **prior,
    'qualified_report': str(report / 'README.md'),
    'candidate_seconds': times['pooled']['candidate'],
    'base_emission_artifact': str(original),
    'artifact': str(candidate),
    'worker': str(candidate / 'worker'),
    'fixture_run': str(stage / 'placed-full-fixtures'),
    'silesia_run': str(corpus_report),
    'native_replay': str(report / 'replay-package.py'),
    'native_replay_inputs': str(report / 'replay-inputs.tar.gz'),
}
temporary = latest.with_name('latest-qualified-placement.tmp')
temporary.write_text(json.dumps(reference, indent=2) + '\n')
temporary.replace(latest)
copyfile(Path(__file__), report / Path(__file__).name)
print(latest)
