"""Save the borrowed search results, proof, and native replay inputs."""
from hashlib import sha256
import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
import tarfile


def load(path):
    return json.loads(path.read_text())


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def file_ms(record):
    return {name: {
        side: {role: value / 1e6 for role, value in record[side][name]['median_ns_per_call'].items()}
        for side in ('forward', 'reverse')
    } for name in record['verified']}


def bundle(stage, report, prior):
    root = stage.parent
    linear = root / 'linear-history-refill'
    search = root / 'search-hit-continuation'
    guard = root / 'guarded-history-fill'
    position = root / 'position-search'
    base = root / 'parser-block-placement'
    replay = root / 'parser-spill-attribution/replay'
    original = base / 'placed-native'
    previous = load(Path(prior['qualified_report']).with_name('build-pins.json'))
    control_artifact = previous['variants']['walking-stable']
    native = stage / 'borrowed-native'
    profile = stage / 'borrowed-profile'
    source, locations = linear / 'walking.clif', search / 'wide-transform.json'
    kernel = linear / 'walking-helper.clif'
    kernel_native = linear / 'walking-helper-native'
    pins = {
        'baseline': {'object': digest(base / 'placed/program.o'), 'worker': digest(base / 'placed/worker'),
                     'code': digest(original / 'region.bin'), 'relocs': digest(original / 'region.relocs')},
        'tool': digest(replay / 'target/release/mech-profiled-block-replay'),
        'source_ir': digest(source), 'search_map': digest(locations),
        'dispatch': {'ir': digest(position / 'dispatch.clif'), 'code': digest(position / 'dispatch-native/region.bin'),
                     'relocs': digest(position / 'dispatch-native/region.relocs')},
        'kernel': {'ir': digest(kernel), 'code': digest(kernel_native / 'region.bin'),
                   'relocs': digest(kernel_native / 'region.relocs')},
        'control': digest(Path(prior['worker'])), 'link_inputs': previous['link_inputs'],
        'qualified_layout': digest(stage / 'qualified-layout.json'),
        'variants': {'borrowed': {
            'ir': digest(stage / 'borrowed.clif'), 'code': digest(native / 'region.bin'),
            'relocs': digest(native / 'region.relocs'), 'expected': digest(profile / 'expected-vcode.txt'),
            'order': digest(profile / 'order.txt'), 'object': digest(stage / 'borrowed/program.o'),
            'worker': digest(stage / 'borrowed/worker'),
        }},
    }
    for key in ('baseline', 'tool', 'dispatch'):
        assert pins[key] == previous[key]
    assert pins['source_ir'] == control_artifact['ir'] and pins['control'] == control_artifact['worker']
    assert pins['kernel'] == {key: control_artifact[f'kernel_{key}'] for key in pins['kernel']}
    assert load(stage / 'qualified-layout.json')['object_sha256'] == control_artifact['object']
    write(report / 'build-pins.json', pins)
    with tarfile.open(report / 'native-inputs.tar.gz', 'w:gz', compresslevel=1) as archive:
        for path, label in (
            (report / 'build-pins.json', 'build-pins.json'),
            (original / 'region.bin', 'original-region/region.bin'),
            (original / 'region.relocs', 'original-region/region.relocs'),
            (source, 'walking-parser.clif'), (locations, 'search-map.json'),
            (kernel, 'kernel.clif'),
            (guard / 'fuse-fill.py', 'fuse-fill.py'), (guard / 'check-link.py', 'check-link.py'),
            (position / 'dispatch.clif', 'dispatch.clif'),
            (linear / 'append-kernel.py', 'append-kernel.py'),
            (linear / 'check-dispatch.py', 'check-dispatch.py'),
            (linear / 'check-anchor.py', 'check-anchor.py'),
            (replay / 'replace-region.py', 'replace-region.py'),
            (root / 'guarded-suffix-walk/check-fused.py', 'check-fused.py'),
            (profile / 'expected-vcode.txt', 'profile/expected-vcode.txt'),
            (profile / 'order.txt', 'profile/order.txt'),
        ):
            archive.add(path, label)
        for name in ('borrow-search.py', 'check-borrowed.py', 'qualified-layout.json',
                     'borrowed-transform.json', 'borrowed-placement.json'):
            archive.add(stage / name, name)
    return pins


def main():
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    prior = load(stage / 'starting-qualification.json')
    report = Path(prior['qualified_report']).parent.parent / stage.name
    report.mkdir(exist_ok=True)

    tools = run_path(str(root / 'guarded-history-fill/archive.py'))
    score = run_path(str(lab / 'quality-round/archive-huffman-and-probe-trials.py'))['strict_score']
    mode = 'borrowed'
    exact = tools['verify'](stage, mode, prior, lab)
    screen, focus_times = tools['timings'](stage / f'{mode}-timing', exact, mode, 'parity', 4, 1)
    assert screen['verified'].keys() == {'dickens', 'reymont', 'webster', 'xml'}
    fixtures, fixture_times = tools['timings'](stage / f'{mode}-full-fixtures', exact, mode, 'incumbent', 81, 3)
    corpus, times = tools['timings'](stage / f'{mode}-full-silesia', exact, mode, 'parity', 12, 1)
    witness = load(stage / 'witness/result.json')
    for shape, row in witness.items():
        assert row['admitted'] + row['rejected'] == 720, shape
        assert row['shared_owners'] + row['distinct_owners'] + row['null_input_owner'] == row['admitted'], shape
    full = {
        'variant': mode, 'fixture_seconds': fixture_times, 'silesia_seconds': times,
        'fixtures': {role: score(fixtures, role) for role in ('candidate', 'incumbent')},
        'silesia': {role: score(corpus, role) for role in ('candidate', 'parity')},
        'file_ms': file_ms(corpus), 'code_layout': load(stage / mode / 'address-check.json'),
        'stable_layout': load(stage / mode / 'anchor-check.json'),
    }
    improved = (
        times['pooled']['candidate'] < prior['candidate_seconds']
        and all(times[way]['candidate'] < times[way]['parity'] for way in ('forward', 'reverse'))
        and len(full['fixtures']['candidate']['wins_both_directions_and_size']) == 81
    )
    summary = {
        'previous_seconds': prior['candidate_seconds'], 'target_seconds': prior['target_seconds'],
        'screen': {'seconds': focus_times, 'file_ms': file_ms(screen)}, 'witness': witness, 'full': full,
        'new_absolute_best': improved, 'pins': bundle(stage, report, prior),
    }
    for name in ('archive.py', 'replay.py', 'link-and-screen.sh', 'qualify.sh'):
        copyfile(stage / name, report / name)
    write(report / 'summary.json', summary)
    with gzip.open(report / 'observations.json.gz', 'wt', compresslevel=1) as stream:
        json.dump({'streams': exact, 'screen': screen, 'full': {'fixtures': fixtures, 'silesia': corpus}}, stream)
    print(report)


if __name__ == '__main__':
    main()
