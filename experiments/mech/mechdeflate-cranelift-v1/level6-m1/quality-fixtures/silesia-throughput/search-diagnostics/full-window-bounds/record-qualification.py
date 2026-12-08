"""Record the replayed full-window guard and history-access changes after complete qualification."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')


stage = Path(__file__).resolve().parent
latest = stage.parent / 'latest-qualified.json'
prior = read(stage / 'starting-qualification.json')
assert read(latest) == prior
parser = ArgumentParser(description=__doc__)
parser.add_argument('--report', type=Path)
args = parser.parse_args()
report = args.report or Path(prior['qualified_report']).parent.parent / stage.name
complete = read(report / 'summary.json')
assert complete['new_absolute_best']
full = complete['full']
mode = full['variant']
pins = complete['pins']['variants'][mode]
replay = read(report / 'replay-hashes.json')
assert replay['variant'] == mode
folder = stage / mode
worker, obj = folder / 'worker', folder / 'program.o'
for name, candidate in (('worker', worker), ('object', obj)):
    assert sha256(candidate.read_bytes()).hexdigest() == replay[name] == pins[name]
fixtures, corpus = full['fixtures']['candidate'], full['silesia']['candidate']
assert fixtures['strict_timing_wins'] == {'forward': 81, 'reverse': 81}
assert len(fixtures['wins_both_directions_and_size']) == 81
assert (fixtures['byte_identical'], fixtures['smaller']) == (74, 7)
assert corpus['byte_identical'] == 12
assert corpus['compressed_bytes'] == corpus['libdeflate_compressed_bytes'] == 67_509_984
times = full['silesia_seconds']
assert all(row['candidate'] < row['parity'] for row in times.values())
assert times['pooled']['candidate'] < prior['candidate_seconds']
assert (report / 'README.md').is_file()

source = Path(prior['base_emission_artifact'])
for name in ('fragment.mec', 'program.mecb', 'compiler.mcfg'):
    deployed = folder / name
    if not deployed.exists():
        deployed.symlink_to((source / name).resolve())
native = folder / 'native'
native.mkdir(exist_ok=True)
if not (native / 'program.o').exists():
    (native / 'program.o').symlink_to(obj)
copyfile(report / 'build-pins.json', folder / 'build-pins.json')

silesia_run = stage / f'{mode}-full-silesia'
per_file = {}
for name, row in corpus['fixtures'].items():
    medians = row['median_ns_per_call']
    per_file[name] = {
        **row['time_over_libdeflate'],
        'candidate_median_ms': {direction: data['candidate'] / 1e6 for direction, data in medians.items()},
        'libdeflate_median_ms': {direction: data['libdeflate'] / 1e6 for direction, data in medians.items()},
        'bytes': {'candidate': row['stream']['bytes'], 'libdeflate': row['libdeflate_stream']['bytes']},
    }
write(silesia_run / 'summary.json', {
    'sum_mean_of_direction_medians_seconds': {role: times['pooled'][role] for role in ('candidate', 'libdeflate')},
    'total_compressed_bytes': {role: 67_509_984 for role in ('candidate', 'libdeflate')},
    'wins_in_both_directions': corpus['wins_both_directions_and_size'],
    'per_file': per_file,
})
new = {
    **prior,
    'qualified_report': str(report / 'README.md'),
    'candidate_seconds': times['pooled']['candidate'],
    'artifact': str(folder),
    'worker': str(worker),
    'fixture_run': str(stage / f'{mode}-full-fixtures'),
    'silesia_run': str(silesia_run),
    'parser_native': str(native),
    'parser_extension': str(native / 'extension.bin'),
    'parser_extension_offset': full['transform']['extension_start'],
    'native_replay': str(report / 'replay.py'),
    'native_replay_inputs': str(report / 'native-inputs.tar.gz'),
}
copyfile(Path(__file__), report / Path(__file__).name)
if (folder / 'refill-native').is_dir():
    refill = folder / 'refill-native'
    assert sha256((refill / 'region.bin').read_bytes()).hexdigest() == replay['refill_code']
    new['refill_native'] = str(refill)
temporary = latest.with_name('latest-qualified-full-window-bounds.tmp')
write(temporary, new)
temporary.replace(latest)
print(latest)
