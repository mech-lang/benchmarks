"""Archive the independent comparison for the address-preserving parser."""
from hashlib import sha256
import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
import tarfile


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


stage = Path(__file__).resolve().parent
root = stage.parent
lab = root.parent
mode = 'scalar-stable'
freeze = read(stage / 'starting-qualification.json')
report = Path(freeze['qualified_report']).parent.parent / stage.name
original = read(report / 'summary.json')
previous = root / 'parser-block-placement'
tooling = root / 'parser-spill-attribution/replay'
helpers = run_path(str(stage / 'archive.py'))
exact = helpers['verify'](stage, mode, freeze, lab)
fixture, _ = helpers['timings'](stage / f'{mode}-full-fixtures', exact, mode, 'incumbent', 81, 3)
silesia, times = helpers['timings'](stage / f'{mode}-full-silesia', exact, mode, 'parity', 12, 1)
score = run_path(str(lab / 'quality-round/archive-huffman-and-probe-trials.py'))['strict_score']
placement = read(stage / mode / 'address-check.json')
assert placement['preserved_linked_text_symbols'] == 169
assert placement['entry'] != placement['new_body']
assert original['full']['fixtures']['candidate']['strict_timing_wins'] == {'forward': 81, 'reverse': 79}

pins = original['build_pins']
geometry = {
    'baseline_object': digest(previous / 'placed/program.o'),
    'baseline_worker': digest(previous / 'placed/worker'),
    'baseline_code': digest(previous / 'placed-native/region.bin'),
    'baseline_relocations': digest(previous / 'placed-native/region.relocs'),
    'candidate_object': digest(stage / mode / 'program.o'),
    'candidate_worker': digest(stage / mode / 'worker'),
}
assert geometry['baseline_worker'] == pins['prior_worker_sha256']
assert geometry['candidate_worker'] == exact['worker_sha256'][mode]
object_report = read(stage / mode / 'object-report.json')
assert geometry['candidate_object'] == object_report['object_sha256']
summary = {
    'variant': mode,
    'fixtures': {role: score(fixture, role) for role in ('candidate', 'incumbent')},
    'silesia': {role: score(silesia, role) for role in ('candidate', 'parity')},
    'silesia_seconds': times,
    'ratio': times['pooled']['candidate'] / times['pooled']['libdeflate'],
    'previous_seconds': freeze['candidate_seconds'],
    'goal_seconds': freeze['target_seconds'],
    'geometry': geometry, 'addresses': placement, 'object': object_report,
}
(report / 'stable-comparison.json').write_text(json.dumps(summary, indent=2) + '\n')
with gzip.open(report / 'stable-observations.json.gz', 'wt', compresslevel=1) as handle:
    json.dump({'stream_checks': exact, 'fixtures': fixture, 'silesia': silesia}, handle)
(report / 'stable-pins.json').write_text(json.dumps({
    'geometry': geometry, 'links': pins['link_inputs'], 'tool': pins['compiler_tool_sha256'],
    'scalar': pins['variants']['scalar'],
}, indent=2) + '\n')
with tarfile.open(report / 'stable-native-inputs.tar.gz', 'w:gz', compresslevel=1) as archive:
    for source, label in (
        (report / 'stable-pins.json', 'stable-pins.json'),
        (tooling / 'captured-parser.clif', 'captured-parser.clif'),
        (tooling / 'replace-region.py', 'replace-region.py'),
        (stage / 'append-parser.py', 'append-parser.py'),
        (stage / 'check-link.py', 'check-link.py'),
        (stage / 'fuse-fill.py', 'fuse-fill.py'),
        (stage / 'scalar-profile/order.txt', 'profile/order.txt'),
        (stage / 'scalar-profile/expected-vcode.txt', 'profile/expected-vcode.txt'),
        (previous / 'placed-native/region.bin', 'baseline-region/region.bin'),
        (previous / 'placed-native/region.relocs', 'baseline-region/region.relocs'),
    ):
        archive.add(source, arcname=label)
for name in ('archive-stable.py', 'append-parser.py', 'check-link.py', 'replay-stable.py'):
    copyfile(stage / name, report / name)
print(json.dumps({key: data['strict_timing_wins'] for key, data in summary['fixtures'].items()}, indent=2))
print(json.dumps(times, indent=2))
