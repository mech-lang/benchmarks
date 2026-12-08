"""Save the refill trials, complete benchmark, and native replay inputs."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
import tarfile

MODES = ('linear', 'kernel', 'packed', 'walking')
ANCHORED = 'walking-stable'


def load(path):
    return json.loads(path.read_text())


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def file_ms(record):
    return {name: {
        direction: {role: ns / 1e6 for role, ns in record[direction][name]['median_ns_per_call'].items()}
        for direction in ('forward', 'reverse')
    } for name in record['verified']}


def bundle(stage, report, prior):
    root = stage.parent
    guard = root / 'guarded-history-fill'
    position = root / 'position-search'
    base = root / 'parser-block-placement'
    replay = root / 'parser-spill-attribution/replay'
    original = base / 'placed-native'
    previous = load(Path(prior['qualified_report']).with_name('build-pins.json'))
    source = root / 'search-hit-continuation/wide.clif'
    pins = {
        'baseline': {'object': digest(base / 'placed/program.o'), 'worker': digest(base / 'placed/worker'),
                     'code': digest(original / 'region.bin'), 'relocs': digest(original / 'region.relocs')},
        'tool': digest(replay / 'target/release/mech-profiled-block-replay'),
        'source_ir': digest(source),
        'dispatch': {'ir': digest(position / 'dispatch.clif'), 'code': digest(position / 'dispatch-native/region.bin'),
                     'relocs': digest(position / 'dispatch-native/region.relocs')},
        'control': digest(Path(prior['worker'])), 'link_inputs': previous['link_inputs'],
        'variants': {},
    }
    for key in ('baseline', 'tool', 'dispatch'):
        assert pins[key] == previous[key]
    assert pins['source_ir'] == previous['variants']['wide']['ir']
    assert pins['control'] == previous['variants']['wide']['worker']
    for mode in (*MODES, ANCHORED):
        underlying = 'walking' if mode == ANCHORED else mode
        native, profile = stage / f'{underlying}-native', stage / f'{underlying}-profile'
        files = {'ir': stage / f'{underlying}.clif', 'code': native / 'region.bin', 'relocs': native / 'region.relocs',
                 'expected': profile / 'expected-vcode.txt', 'order': profile / 'order.txt',
                 'object': stage / mode / 'program.o', 'worker': stage / mode / 'worker'}
        if mode in ('kernel', 'walking', ANCHORED):
            helper = 'helper' if mode == 'kernel' else 'walking-helper'
            files.update(kernel_ir=stage / f'{helper}.clif',
                         kernel_code=stage / f'{helper}-native/region.bin',
                         kernel_relocs=stage / f'{helper}-native/region.relocs')
        pins['variants'][mode] = {key: digest(path) for key, path in files.items()}
    pins['qualified_layout'] = digest(stage / 'qualified-layout.json')
    assert load(stage / 'qualified-layout.json')['object_sha256'] == previous['variants']['wide']['object']
    write(report / 'build-pins.json', pins)
    with tarfile.open(report / 'native-inputs.tar.gz', 'w:gz', compresslevel=1) as archive:
        for value, label in (
            (report / 'build-pins.json', 'build-pins.json'),
            (original / 'region.bin', 'original-region/region.bin'),
            (original / 'region.relocs', 'original-region/region.relocs'),
            (source, 'wide-parser.clif'),
            (guard / 'fuse-fill.py', 'fuse-fill.py'),
            (guard / 'scalar-transform.json', 'retained-fills.json'),
            (guard / 'check-fill.py', 'check-fill.py'),
            (guard / 'check-link.py', 'check-link.py'),
            (position / 'dispatch.clif', 'dispatch.clif'),
            (position / 'append-dispatch.py', 'append-dispatch.py'),
            (replay / 'replace-region.py', 'replace-region.py'),
        ):
            archive.add(value, label)
        for name in ('linear-refill.py', 'check-refill.py', 'append-kernel.py',
                     'check-dispatch.py', 'check-anchor.py', 'qualified-layout.json'):
            archive.add(stage / name, name)
        for mode in MODES:
            for name in ('expected-vcode.txt', 'order.txt'):
                archive.add(stage / f'{mode}-profile' / name, f'{mode}/{name}')
            for name in ('transform', 'placement'):
                archive.add(stage / f'{mode}-{name}.json', f'{mode}/{name}.json')
    return pins


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('qualified_candidate', choices=(ANCHORED,))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    prior = load(stage / 'starting-qualification.json')
    report = Path(prior['qualified_report']).parent.parent / stage.name
    report.mkdir(exist_ok=True)

    functions = run_path(str(root / 'guarded-history-fill/archive.py'))
    score = run_path(str(lab / 'quality-round/archive-huffman-and-probe-trials.py'))['strict_score']
    raw, exact = {}, {}
    summary = {
        'screens': {}, 'witnesses': {}, 'previous_seconds': prior['candidate_seconds'],
        'target_seconds': prior['target_seconds'],
    }
    for mode in MODES:
        exact[mode] = functions['verify'](stage, mode, prior, lab)
        observations, totals = functions['timings'](stage / f'{mode}-timing', exact[mode], mode, 'parity', 4, 1)
        assert observations['verified'].keys() == {'dickens', 'reymont', 'webster', 'xml'}
        raw[mode] = {'streams': exact[mode], 'screen': observations}
        summary['screens'][mode] = {'seconds': totals, 'file_ms': file_ms(observations),
                                    'code_layout': load(stage / mode / 'address-check.json')}
        witness = load(stage / f'{mode}-witness/result.json')
        assert witness['guard_cases'] == {'accepted_cases': 170, 'guard_fallbacks': 57, 'positions': 40820}
        assert witness['large_fills'] == {'cases': 40, 'positions': 524336}
        if mode in ('kernel', 'walking'):
            assert witness['kernel_fills'] == witness['large_fills']
        summary['witnesses'][mode] = witness
    exact[ANCHORED] = functions['verify'](stage, ANCHORED, prior, lab)
    raw[ANCHORED] = {'streams': exact[ANCHORED]}
    for key, mode in (('unanchored_full', 'walking'), ('full', args.qualified_candidate)):
        fixtures, fixture_times = functions['timings'](stage / f'{mode}-full-fixtures', exact[mode], mode, 'incumbent', 81, 3)
        corpus, times = functions['timings'](stage / f'{mode}-full-silesia', exact[mode], mode, 'parity', 12, 1)
        raw[key] = {'fixtures': fixtures, 'silesia': corpus}
        summary[key] = {
            'variant': mode, 'fixture_seconds': fixture_times, 'silesia_seconds': times,
            'fixtures': {role: score(fixtures, role) for role in ('candidate', 'incumbent')},
            'silesia': {role: score(corpus, role) for role in ('candidate', 'parity')},
            'file_ms': file_ms(corpus),
            'code_layout': load(stage / mode / 'address-check.json'),
        }
    full = summary['full']
    times = full['silesia_seconds']
    full['stable_layout'] = load(stage / ANCHORED / 'anchor-check.json')
    summary['new_absolute_best'] = (
        times['pooled']['candidate'] < prior['candidate_seconds']
        and all(times[direction]['candidate'] < times[direction]['parity'] for direction in ('forward', 'reverse'))
        and len(full['fixtures']['candidate']['wins_both_directions_and_size']) == 81
    )
    summary['pins'] = bundle(stage, report, prior)
    for name in ('archive.py', 'replay.py', 'emit.sh', 'link-and-screen.sh', 'qualify.sh'):
        copyfile(stage / name, report / name)
    write(report / 'summary.json', summary)
    with gzip.open(report / 'observations.json.gz', 'wt', compresslevel=1) as stream:
        json.dump(raw, stream)
    print(report)


if __name__ == '__main__':
    main()
