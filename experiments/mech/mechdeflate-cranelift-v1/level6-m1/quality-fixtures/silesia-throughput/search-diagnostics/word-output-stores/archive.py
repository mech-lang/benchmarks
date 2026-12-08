"""Archive the native profile, focus screens, and full refill comparison."""
from hashlib import sha256
import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
import tarfile

MODES = ('word', 'direct-fill')


def load(path):
    return json.loads(path.read_text())


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def relative_ms(record):
    return {name: {
        way: {role: value / 1e6 for role, value in record[way][name]['median_ns_per_call'].items()}
        for way in ('forward', 'reverse')
    } for name in record['verified']}


def profile_summary(stage, report):
    source = stage.parent / 'position-phase-profile'
    current = load(source / 'profile.json')
    assert len(current['checks']) == len(current['profiles']) == 12
    groups = load(stage / 'word-transform.json')['store_groups']
    writes = {block for group in groups for block in (group['entry'], *group['eliminated'])}
    profile = {}
    for name, row in current['profiles'].items():
        count = current['checks'][name]['samples']
        groups = row['groups']
        assert sum(groups.values()) == count
        stores = sum(value for labels, value in row['blocks'].items()
                     if any(int(block) in writes for block in labels.split('/') if block))
        profile[name] = {
            'samples': count, 'word_store_groups': stores,
            'outlined_refill': groups.get('_mech_compact_numeric_25669_vector', 0),
            'direct_refill': groups.get('Index refill', 0),
            'initial_search': groups.get('Initial search', 0),
            'lazy_search': groups.get('Lazy search', 0),
        }
    with gzip.open(report / 'profile.json.gz', 'wt', compresslevel=1) as stream:
        json.dump(current, stream)
    with tarfile.open(report / 'profile-inputs.tar.gz', 'w:gz', compresslevel=1) as archive:
        for name in ('build-profile-host.py', 'sample-host.c', 'sample.py', 'map-profile.py',
                     'build-pins.json', 'starting-qualification.json'):
            archive.add(source / name, name)
        archive.add(source / 'samples', 'samples')
    return profile


def bundle(stage, report):
    root = stage.parent
    position = root / 'position-search'
    base = root / 'parser-block-placement'
    replay = root / 'parser-spill-attribution/replay'
    pins = load(report.parent / 'position-search/build-pins.json')
    original = base / 'placed-native'
    inherited = {
        'baseline': {'object': digest(base / 'placed/program.o'), 'worker': digest(base / 'placed/worker'),
                     'code': digest(original / 'region.bin'), 'relocs': digest(original / 'region.relocs')},
        'tool': digest(replay / 'target/release/mech-profiled-block-replay'),
        'source_ir': digest(position / 'position.clif'),
        'dispatch': {'ir': digest(position / 'dispatch.clif'), 'code': digest(position / 'dispatch-native/region.bin'),
                     'relocs': digest(position / 'dispatch-native/region.relocs')},
        'control': digest(position / 'position-dispatch/worker'),
        'link_inputs': pins['link_inputs'],
        'variants': {},
    }
    assert inherited['baseline'] == pins['baseline'] and inherited['tool'] == pins['tool']
    assert inherited['source_ir'] == pins['variants']['position']['ir']
    assert inherited['control'] == pins['variants']['position-dispatch']['worker']
    for mode in MODES:
        native, profile = stage / f'{mode}-native', stage / f'{mode}-profile'
        paths = {
            'ir': stage / f'{mode}.clif', 'code': native / 'region.bin', 'relocs': native / 'region.relocs',
            'expected': profile / 'expected-vcode.txt', 'order': profile / 'order.txt',
            'object': stage / mode / 'program.o', 'worker': stage / mode / 'worker',
        }
        inherited['variants'][mode] = {name: digest(path) for name, path in paths.items()}
    write(report / 'build-pins.json', inherited)
    with tarfile.open(report / 'native-inputs.tar.gz', 'w:gz', compresslevel=1) as archive:
        for path, label in (
            (report / 'build-pins.json', 'build-pins.json'),
            (original / 'region.bin', 'original-region/region.bin'),
            (original / 'region.relocs', 'original-region/region.relocs'),
            (position / 'position.clif', 'position-parser.clif'),
            (position / 'dispatch.clif', 'dispatch.clif'),
            (position / 'append-dispatch.py', 'append-dispatch.py'),
            (position / 'check-dispatch.py', 'check-dispatch.py'),
            (root / 'guarded-history-fill/fuse-fill.py', 'fuse-fill.py'),
            (root / 'guarded-history-fill/check-link.py', 'check-link.py'),
            (replay / 'replace-region.py', 'replace-region.py'),
        ):
            archive.add(path, label)
        for file in ('coalesce-output.py', 'check-store.py', 'route-fill.py'):
            archive.add(stage / file, file)
        for mode in MODES:
            for name in ('expected-vcode.txt', 'order.txt'):
                archive.add(stage / f'{mode}-profile' / name, f'{mode}/{name}')
            for name in ('transform', 'placement'):
                archive.add(stage / f'{mode}-{name}.json', f'{mode}/{name}.json')
    return inherited


def main():
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    prior = load(stage / 'starting-qualification.json')
    report = Path(prior['qualified_report']).parent.parent / stage.name
    report.mkdir(exist_ok=True)
    tools = run_path(str(root / 'guarded-history-fill/archive.py'))
    strict = run_path(str(lab / 'quality-round/archive-huffman-and-probe-trials.py'))['strict_score']
    raw = {}
    summary = {'previous_seconds': prior['candidate_seconds'], 'target_seconds': prior['target_seconds'],
               'screens': {}, 'profile': profile_summary(stage, report),
               'wide_store_witness': load(stage / 'witness/result.json')}
    checked = {}
    for mode in MODES:
        verified = tools['verify'](stage, mode, prior, lab)
        checked[mode] = verified
        assert len(verified['fixtures']) == 81 and len(verified['silesia']) == 12
        observations, times = tools['timings'](stage / f'{mode}-timing', verified, mode, 'parity', 4, 1)
        assert observations['verified'].keys() == {'dickens', 'reymont', 'webster', 'xml'}
        raw[mode] = {'streams': verified, 'screen': observations}
        summary['screens'][mode] = {'seconds': times, 'file_ms': relative_ms(observations),
                                    'code_layout': load(stage / mode / 'address-check.json')}
    mode = 'direct-fill'
    exact = checked[mode]
    fixtures, fixture_times = tools['timings'](stage / f'{mode}-full-fixtures', exact, mode, 'incumbent', 81, 3)
    corpus, silesia_times = tools['timings'](stage / f'{mode}-full-silesia', exact, mode, 'parity', 12, 1)
    raw['full'] = {'fixtures': fixtures, 'silesia': corpus}
    summary['full'] = {
        'variant': mode, 'fixture_seconds': fixture_times, 'silesia_seconds': silesia_times,
        'fixtures': {role: strict(fixtures, role) for role in ('candidate', 'incumbent')},
        'silesia': {role: strict(corpus, role) for role in ('candidate', 'parity')},
        'file_ms': relative_ms(corpus),
    }
    summary['new_absolute_best'] = (
        silesia_times['pooled']['candidate'] < prior['candidate_seconds']
        and all(silesia_times[direction]['candidate'] < silesia_times[direction]['parity']
                for direction in ('forward', 'reverse'))
        and len(summary['full']['fixtures']['candidate']['wins_both_directions_and_size']) == 81
    )
    summary['pins'] = bundle(stage, report)
    copyfile(stage / 'replay.py', report / 'replay.py')
    for name in ('archive.py', 'qualify.sh', 'link-and-screen.sh'):
        copyfile(stage / name, report / name)
    write(report / 'summary.json', summary)
    with gzip.open(report / 'observations.json.gz', 'wt', compresslevel=1) as stream:
        json.dump(raw, stream)
    print(report)


if __name__ == '__main__':
    main()
