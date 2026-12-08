"""Preserve the match return and writer screens and any qualified comparison."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
import tarfile

FORWARD = ('continuations', 'stack-copies', 'forwarded')
DECISIONS = ('direct', 'split')
MODES = (*FORWARD, *DECISIONS, 'word-stores')
COMPILE_ONLY = 'continuations'


def load(path):
    return json.loads(path.read_text())


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def timings_by_file(record):
    return {name: {
        side: {role: ns / 1e6 for role, ns in record[side][name]['median_ns_per_call'].items()}
        for side in ('forward', 'reverse')
    } for name in record['verified']}


def location(stage, mode):
    return stage.parent / 'forwarded-parser-context' if mode in FORWARD else stage


def bundle(stage, report, prior):
    root = stage.parent
    admitted = root / 'admitted-search-guards'
    forwarded = root / 'forwarded-parser-context'
    borrow = root / 'borrowed-window-search'
    guard = root / 'guarded-history-fill'
    linear = root / 'linear-history-refill'
    position = root / 'position-search'
    output = root / 'word-output-stores'
    replay = root / 'parser-spill-attribution/replay'
    original = root / 'parser-block-placement/placed-native'
    previous = load(Path(prior['qualified_report']).with_name('build-pins.json'))
    source, borrow_map = admitted / 'admitted.clif', admitted / 'admitted-witness-map.json'
    search_map = root / 'search-hit-continuation/wide-transform.json'
    frozen = previous['variants']['admitted']
    pins = {
        **{name: previous[name] for name in ('baseline', 'dispatch', 'kernel', 'tool', 'link_inputs')},
        'source_ir': digest(source), 'borrow_map': digest(borrow_map), 'search_map': digest(search_map),
        'control': digest(Path(prior['worker'])), 'qualified_layout': digest(stage / 'qualified-layout.json'),
        'variants': {},
    }
    assert pins['source_ir'] == frozen['ir'] and pins['control'] == frozen['worker']
    assert pins['search_map'] == previous['search_map']
    assert load(stage / 'qualified-layout.json')['object_sha256'] == frozen['object']
    for mode in MODES:
        paths = location(stage, mode)
        native, profile = paths / f'{mode}-native', paths / f'{mode}-profile'
        files = {'ir': paths / f'{mode}.clif', 'code': native / 'region.bin', 'relocs': native / 'region.relocs',
                 'expected': profile / 'expected-vcode.txt', 'order': profile / 'order.txt'}
        if mode != COMPILE_ONLY:
            files.update(object=paths / mode / 'program.o', worker=paths / mode / 'worker')
        pins['variants'][mode] = {kind: digest(file) for kind, file in files.items()}
    write(report / 'build-pins.json', pins)
    with tarfile.open(report / 'native-inputs.tar.gz', 'w:gz', compresslevel=1) as archive:
        for file, label in (
            (report / 'build-pins.json', 'build-pins.json'),
            (source, 'admitted-parser.clif'),
            (borrow_map, 'borrowed-transform.json'),
            (search_map, 'search-map.json'),
            (forwarded / 'forward-context.py', 'forward-context.py'),
            (borrow / 'borrow-search.py', 'borrow-search.py'),
            (guard / 'fuse-fill.py', 'fuse-fill.py'),
            (guard / 'check-link.py', 'check-link.py'),
            (root / 'guarded-suffix-walk/check-fused.py', 'check-fused.py'),
            (root / 'guarded-suffix-walk/project-layout.py', 'project-layout.py'),
            (position / 'dispatch.clif', 'dispatch.clif'),
            (linear / 'walking-helper.clif', 'kernel.clif'),
            (linear / 'append-kernel.py', 'append-kernel.py'),
            (linear / 'check-dispatch.py', 'check-dispatch.py'),
            (linear / 'check-anchor.py', 'check-anchor.py'),
            (output / 'coalesce-output.py', 'coalesce-output.py'),
            (output / 'check-store.py', 'check-store.py'),
            (replay / 'replace-region.py', 'replace-region.py'),
            (original / 'region.bin', 'original-region/region.bin'),
            (original / 'region.relocs', 'original-region/region.relocs'),
        ):
            archive.add(file, label)
        for name in ('match-branches.py', 'word-store-trial.py', 'check-prefix.py',
                     'check-decisions.py', 'qualified-layout.json'):
            archive.add(stage / name, name)
        for mode in MODES:
            paths = location(stage, mode)
            for name in ('expected-vcode.txt', 'order.txt'):
                archive.add(paths / f'{mode}-profile' / name, f'{mode}/{name}')
            for name in ('transform', 'placement', 'witness-map'):
                archive.add(paths / f'{mode}-{name}.json', f'{mode}/{name}.json')
    return pins


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--full', choices=tuple(mode for mode in MODES if mode != COMPILE_ONLY))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    prior = load(stage / 'starting-qualification.json')
    report = Path(prior['qualified_report']).parent.parent / stage.name
    report.mkdir(exist_ok=True)
    tools = run_path(str(root / 'guarded-history-fill/archive.py'))
    score = run_path(str(lab / 'quality-round/archive-huffman-and-probe-trials.py'))['strict_score']
    raw, exact = {}, {}
    summary = {'screens': {}, 'compiled_only': {},
               'previous_seconds': prior['candidate_seconds'], 'target_seconds': prior['target_seconds'],
               'new_absolute_best': False}
    for mode in MODES:
        trial = location(stage, mode)
        witness = load(trial / f'{mode}-witness/result.json')
        for kind in ('initial', 'lazy'):
            row = witness[kind]
            assert row['admitted'] == 499 and row['rejected'] == 221
            assert row['shared_owners'] + row['distinct_owners'] + row['null_input_owner'] == row['admitted']
        transform = load(trial / f'{mode}-transform.json')
        details = {
            'witness': witness, 'transformation': transform,
            'parser_bytes': (trial / f'{mode}-native/region.bin').stat().st_size,
        }
        if mode == COMPILE_ONLY:
            assert not (trial / mode / 'worker').is_file()
            summary['compiled_only'][mode] = details
            continue
        exact[mode] = tools['verify'](trial, mode, prior, lab)
        observations, times = tools['timings'](trial / f'{mode}-timing', exact[mode], mode, 'parity', 4, 1)
        assert observations['verified'].keys() == {'dickens', 'reymont', 'webster', 'xml'}
        anchor = load(trial / mode / 'anchor-check.json')
        assert anchor['identical_text_prefix_bytes'] == 995_968 and anchor['identical_dispatch_bytes'] == 64
        raw[mode] = {'streams': exact[mode], 'screen': observations}
        summary['screens'][mode] = {
            **details, 'seconds': times, 'file_ms': timings_by_file(observations),
            'paired_score': score(observations, 'candidate'), 'link_anchor': anchor,
            'code_layout': load(trial / mode / 'object-report.json'),
        }
        if mode in DECISIONS:
            checks = load(trial / f'{mode}-decisions/result.json')
            assert {site: row['checks'] for site, row in checks.items()} == {'initial': 3969, 'lazy': 729}
            summary['screens'][mode]['match_checks'] = checks
        if mode == 'word-stores':
            checks = load(trial / 'word-store-witness/result.json')
            assert (checks['writes'], checks['bounds_rejections']) == (7381, 10292)
            summary['screens'][mode]['store_checks'] = checks
    if mode := args.full:
        trial = location(stage, mode)
        fixtures, fixture_times = tools['timings'](trial / f'{mode}-full-fixtures', exact[mode], mode, 'incumbent', 81, 3)
        silesia, times = tools['timings'](trial / f'{mode}-full-silesia', exact[mode], mode, 'parity', 12, 1)
        raw['full'] = {'fixtures': fixtures, 'silesia': silesia}
        full = {
            'variant': mode, 'fixture_seconds': fixture_times, 'silesia_seconds': times,
            'fixtures': {role: score(fixtures, role) for role in ('candidate', 'incumbent')},
            'silesia': {role: score(silesia, role) for role in ('candidate', 'parity')},
            'file_ms': timings_by_file(silesia),
        }
        summary['full'] = full
        summary['new_absolute_best'] = (
            times['pooled']['candidate'] < prior['candidate_seconds']
            and all(times[way]['candidate'] < times[way]['parity'] for way in ('forward', 'reverse'))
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
