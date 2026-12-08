"""Preserve the coordinate, vector, and selected append experiments."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
import tarfile

STAGES = {
    'position': 'match-walk-coordinates',
    'relative': 'match-walk-coordinates',
    'vector': 'vector-match-extension',
    'vector-long': 'vector-match-extension',
    'staged': 'vector-match-extension',
    'scalar-staged': 'vector-match-extension',
    'hot-direct': 'hot-output-appends',
}


def load(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')


def file_ms(record):
    return {name: {
        way: {role: ns / 1e6 for role, ns in record[way][name]['median_ns_per_call'].items()}
        for way in ('forward', 'reverse')
    } for name in record['verified']}


def bundle(root, stage, report, freeze):
    previous = load(Path(freeze['qualified_report']).with_name('build-pins.json'))
    original = root / 'parser-block-placement/placed-native'
    base = root / 'match-result-branches'
    writer = root / 'hot-output-appends'
    borrowed = root / 'borrowed-window-search'
    guard = root / 'guarded-history-fill'
    linear = root / 'linear-history-refill'
    position = root / 'position-search'
    replay = root / 'parser-spill-attribution/replay'
    source = base / 'word-stores.clif'
    borrow_map = base / 'word-stores-witness-map.json'
    store_map = base / 'word-stores-transform.json'
    search_map = root / 'search-hit-continuation/wide-transform.json'
    layout = stage / 'qualified-layout.json'
    pins = {
        **{name: previous[name] for name in ('baseline', 'dispatch', 'kernel', 'tool', 'link_inputs')},
        'source_ir': digest(source), 'borrow_map': digest(borrow_map), 'store_map': digest(store_map),
        'search_map': digest(search_map), 'qualified_layout': digest(layout),
        'control': digest(Path(freeze['worker'])), 'variants': {},
    }
    prior = previous['variants']['word-stores']
    assert pins['source_ir'] == prior['ir'] and pins['control'] == prior['worker']
    assert pins['search_map'] == previous['search_map']
    assert load(layout)['object_sha256'] == prior['object']
    for mode, name in STAGES.items():
        trial = root / name
        profile, native = trial / f'{mode}-profile', trial / f'{mode}-native'
        files = {'ir': trial / f'{mode}.clif', 'code': native / 'region.bin', 'relocs': native / 'region.relocs',
                 'expected': profile / 'expected-vcode.txt', 'order': profile / 'order.txt',
                 'object': trial / mode / 'program.o', 'worker': trial / mode / 'worker'}
        pins['variants'][mode] = {role: digest(location) for role, location in files.items()}
    write(report / 'build-pins.json', pins)
    with tarfile.open(report / 'native-inputs.tar.gz', 'w:gz', compresslevel=1) as archive:
        for path, label in (
            (report / 'build-pins.json', 'build-pins.json'),
            (source, 'word-store-parser.clif'),
            (borrow_map, 'borrowed-transform.json'),
            (store_map, 'word-stores-transform.json'),
            (search_map, 'search-map.json'),
            (layout, 'qualified-layout.json'),
            (borrowed / 'borrow-search.py', 'borrow-search.py'),
            (guard / 'fuse-fill.py', 'fuse-fill.py'),
            (guard / 'check-link.py', 'check-link.py'),
            (root / 'guarded-suffix-walk/check-fused.py', 'check-fused.py'),
            (root / 'guarded-suffix-walk/project-layout.py', 'project-layout.py'),
            (root / 'word-output-stores/coalesce-output.py', 'coalesce-output.py'),
            (position / 'dispatch.clif', 'dispatch.clif'),
            (linear / 'walking-helper.clif', 'kernel.clif'),
            (linear / 'append-kernel.py', 'append-kernel.py'),
            (linear / 'check-dispatch.py', 'check-dispatch.py'),
            (linear / 'check-anchor.py', 'check-anchor.py'),
            (replay / 'replace-region.py', 'replace-region.py'),
            (original / 'region.bin', 'original-region/region.bin'),
            (original / 'region.relocs', 'original-region/region.relocs'),
            (root / 'match-walk-coordinates/walk-coordinates.py', 'walk-coordinates.py'),
            (stage / 'vector-extension.py', 'vector-extension.py'),
            (stage / 'check-prefix.py', 'check-prefix.py'),
            (writer / 'word-buffer-reuse.py', 'word-buffer-reuse.py'),
            (writer / 'check-word-append.py', 'check-word-append.py'),
        ):
            archive.add(path, label)
        for mode, name in STAGES.items():
            trial = root / name
            for filename in ('expected-vcode.txt', 'order.txt'):
                archive.add(trial / f'{mode}-profile' / filename, f'{mode}/{filename}')
            for role in ('transform', 'placement', 'witness-map'):
                archive.add(trial / f'{mode}-{role}.json', f'{mode}/{role}.json')
    return pins


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--full', choices=tuple(STAGES))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    freeze = load(stage / 'starting-qualification.json')
    report = Path(freeze['qualified_report']).parent.parent / stage.name
    report.mkdir(exist_ok=True)
    tools = run_path(str(root / 'guarded-history-fill/archive.py'))
    score = run_path(str(lab / 'quality-round/archive-huffman-and-probe-trials.py'))['strict_score']
    summary = {'screens': {}, 'previous_seconds': freeze['candidate_seconds'],
               'target_seconds': freeze['target_seconds'], 'new_absolute_best': False}
    raw, exact = {}, {}
    for mode, name in STAGES.items():
        trial = root / name
        exact[mode] = tools['verify'](trial, mode, freeze, lab)
        observations, totals = tools['timings'](trial / f'{mode}-timing', exact[mode], mode, 'parity', 4, 1)
        assert observations['verified'].keys() == {'dickens', 'reymont', 'webster', 'xml'}
        witnesses = load(trial / f'{mode}-witness/result.json')
        for row in witnesses.values():
            assert row['admitted'] == 499 and row['rejected'] == 221
            assert row['shared_owners'] + row['distinct_owners'] + row['null_input_owner'] == row['admitted']
            if name == stage.name:
                assert row['extension_widths'] == 1530
        anchor = load(trial / mode / 'anchor-check.json')
        assert anchor['identical_text_prefix_bytes'] == 995_968 and anchor['identical_dispatch_bytes'] == 64
        raw[mode] = {'streams': exact[mode], 'screen': observations}
        row = {'seconds': totals, 'file_ms': file_ms(observations), 'code_layout': load(trial / mode / 'object-report.json'),
               'witness': witnesses, 'link_anchor': anchor, 'paired_score': score(observations, 'candidate')}
        if mode == 'hot-direct':
            checks = load(trial / f'{mode}-append-witness/result.json')
            assert len(checks) == 4 and all((x['checks'], x['accepted']) == (600, 120) for x in checks.values())
            row['append_witness'] = checks
        summary['screens'][mode] = row
    if mode := args.full:
        trial = root / STAGES[mode]
        fixture, fixture_times = tools['timings'](trial / f'{mode}-full-fixtures', exact[mode], mode, 'incumbent', 81, 3)
        corpus, times = tools['timings'](trial / f'{mode}-full-silesia', exact[mode], mode, 'parity', 12, 1)
        raw['full'] = {'fixtures': fixture, 'silesia': corpus}
        full = {
            'variant': mode, 'fixture_seconds': fixture_times, 'silesia_seconds': times,
            'fixtures': {role: score(fixture, role) for role in ('candidate', 'incumbent')},
            'silesia': {role: score(corpus, role) for role in ('candidate', 'parity')},
            'file_ms': file_ms(corpus),
        }
        summary['full'] = full
        summary['new_absolute_best'] = (
            times['pooled']['candidate'] < freeze['candidate_seconds']
            and all(times[direction]['candidate'] < times[direction]['parity'] for direction in ('forward', 'reverse'))
            and len(full['fixtures']['candidate']['wins_both_directions_and_size']) == 81
        )
    summary['pins'] = bundle(root, stage, report, freeze)
    for name in ('archive.py', 'replay.py'):
        copyfile(stage / name, report / name)
    write(report / 'summary.json', summary)
    with gzip.open(report / 'observations.json.gz', 'wt', compresslevel=1) as stream:
        json.dump(raw, stream)
    print(report)


if __name__ == '__main__':
    main()
