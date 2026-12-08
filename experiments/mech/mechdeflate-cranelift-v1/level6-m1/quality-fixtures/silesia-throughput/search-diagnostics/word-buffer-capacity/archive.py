"""Preserve the output reuse trials and full M1 comparison."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
import tarfile

MODES = ('ownership', 'direct', 'capacity')


def load(path):
    return json.loads(path.read_text())


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def file_ms(record):
    return {name: {
        side: {role: ns / 1e6 for role, ns in record[side][name]['median_ns_per_call'].items()}
        for side in ('forward', 'reverse')
    } for name in record['verified']}


def bundle(stage, report, prior):
    root = stage.parent
    borrowed = root / 'borrowed-window-search'
    previous = root / 'match-result-branches'
    output = root / 'word-output-stores'
    linear = root / 'linear-history-refill'
    position = root / 'position-search'
    guard = root / 'guarded-history-fill'
    replay = root / 'parser-spill-attribution/replay'
    original = root / 'parser-block-placement/placed-native'
    prior_pins = load(Path(prior['qualified_report']).with_name('build-pins.json'))
    source = previous / 'word-stores.clif'
    borrow_map = previous / 'word-stores-witness-map.json'
    store_map = previous / 'word-stores-transform.json'
    search_map = root / 'search-hit-continuation/wide-transform.json'
    frozen = prior_pins['variants']['word-stores']
    pins = {
        **{name: prior_pins[name] for name in ('baseline', 'dispatch', 'kernel', 'tool', 'link_inputs')},
        'source_ir': digest(source),
        'borrow_map': digest(borrow_map),
        'store_map': digest(store_map),
        'search_map': digest(search_map),
        'control': digest(Path(prior['worker'])),
        'qualified_layout': digest(stage / 'qualified-layout.json'),
        'variants': {},
    }
    assert pins['source_ir'] == frozen['ir'] and pins['control'] == frozen['worker']
    assert pins['search_map'] == prior_pins['search_map']
    assert load(stage / 'qualified-layout.json')['object_sha256'] == frozen['object']
    for mode in MODES:
        native, profile = stage / f'{mode}-native', stage / f'{mode}-profile'
        files = {'ir': stage / f'{mode}.clif', 'code': native / 'region.bin', 'relocs': native / 'region.relocs',
                 'expected': profile / 'expected-vcode.txt', 'order': profile / 'order.txt',
                 'object': stage / mode / 'program.o', 'worker': stage / mode / 'worker'}
        pins['variants'][mode] = {kind: digest(path) for kind, path in files.items()}
    write(report / 'build-pins.json', pins)
    with tarfile.open(report / 'native-inputs.tar.gz', 'w:gz', compresslevel=1) as archive:
        for source_path, label in (
            (report / 'build-pins.json', 'build-pins.json'),
            (source, 'word-store-parser.clif'),
            (store_map, 'word-stores-transform.json'),
            (output / 'coalesce-output.py', 'coalesce-output.py'),
            (borrow_map, 'borrowed-transform.json'),
            (search_map, 'search-map.json'),
            (borrowed / 'borrow-search.py', 'borrow-search.py'),
            (guard / 'fuse-fill.py', 'fuse-fill.py'),
            (guard / 'check-link.py', 'check-link.py'),
            (root / 'guarded-suffix-walk/check-fused.py', 'check-fused.py'),
            (root / 'guarded-suffix-walk/project-layout.py', 'project-layout.py'),
            (position / 'dispatch.clif', 'dispatch.clif'),
            (linear / 'walking-helper.clif', 'kernel.clif'),
            (linear / 'append-kernel.py', 'append-kernel.py'),
            (linear / 'check-dispatch.py', 'check-dispatch.py'),
            (linear / 'check-anchor.py', 'check-anchor.py'),
            (replay / 'replace-region.py', 'replace-region.py'),
            (original / 'region.bin', 'original-region/region.bin'),
            (original / 'region.relocs', 'original-region/region.relocs'),
        ):
            archive.add(source_path, label)
        for name in ('word-buffer-reuse.py', 'check-prefix.py', 'check-word-append.py', 'qualified-layout.json'):
            archive.add(stage / name, name)
        for mode in MODES:
            for name in ('expected-vcode.txt', 'order.txt'):
                archive.add(stage / f'{mode}-profile' / name, f'{mode}/{name}')
            for name in ('transform', 'placement', 'witness-map'):
                archive.add(stage / f'{mode}-{name}.json', f'{mode}/{name}.json')
    return pins


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('full', choices=MODES)
    cli.add_argument('--report-name', choices=('word-buffer-reuse', 'word-buffer-capacity'), default='word-buffer-reuse')
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    prior = load(stage / 'starting-qualification.json')
    report = Path(prior['qualified_report']).parent.parent / args.report_name
    report.mkdir(exist_ok=True)
    tools = run_path(str(root / 'guarded-history-fill/archive.py'))
    score = run_path(str(lab / 'quality-round/archive-huffman-and-probe-trials.py'))['strict_score']
    raw, exact = {}, {}
    summary = {'screens': {}, 'previous_seconds': prior['candidate_seconds'], 'target_seconds': prior['target_seconds']}
    for mode in MODES:
        exact[mode] = tools['verify'](stage, mode, prior, lab)
        observations, times = tools['timings'](stage / f'{mode}-timing', exact[mode], mode, 'parity', 4, 1)
        assert observations['verified'].keys() == {'dickens', 'reymont', 'webster', 'xml'}
        witness = load(stage / f'{mode}-witness/result.json')
        for kind in ('initial', 'lazy'):
            row = witness[kind]
            assert row['admitted'] == 499 and row['rejected'] == 221
            assert row['shared_owners'] + row['distinct_owners'] + row['null_input_owner'] == row['admitted']
        anchor = load(stage / mode / 'anchor-check.json')
        assert anchor['identical_text_prefix_bytes'] == 995_968 and anchor['identical_dispatch_bytes'] == 64
        checks = load(stage / f'{mode}-append-witness/result.json')
        assert len(checks) == 8
        for row in checks.values():
            if mode == 'ownership':
                assert row['checks'] == 162
            else:
                assert (row['checks'], row['accepted']) == (600, 120)
        raw[mode] = {'streams': exact[mode], 'screen': observations}
        summary['screens'][mode] = {'append_witness': checks,
            'seconds': times, 'file_ms': file_ms(observations),
            'paired_score': score(observations, 'candidate'),
            'witness': witness, 'link_anchor': anchor,
            'code_layout': load(stage / mode / 'object-report.json'),
        }
    mode = args.full
    fixtures, fixture_times = tools['timings'](stage / f'{mode}-full-fixtures', exact[mode], mode, 'incumbent', 81, 3)
    silesia, times = tools['timings'](stage / f'{mode}-full-silesia', exact[mode], mode, 'parity', 12, 1)
    raw['full'] = {'fixtures': fixtures, 'silesia': silesia}
    full = {
        'variant': mode, 'fixture_seconds': fixture_times, 'silesia_seconds': times,
        'fixtures': {role: score(fixtures, role) for role in ('candidate', 'incumbent')},
        'silesia': {role: score(silesia, role) for role in ('candidate', 'parity')},
        'file_ms': file_ms(silesia),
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
