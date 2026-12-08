"""Archive the bounded-search experiments and the full M1 comparison."""
from hashlib import sha256
import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
import tarfile

MODES = ('cursor', 'wide', 'count-first')


def load(path):
    return json.loads(path.read_text())


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def file_ms(record):
    return {name: {
        direct: {role: ns / 1e6 for role, ns in record[direct][name]['median_ns_per_call'].items()}
        for direct in ('forward', 'reverse')
    } for name in record['verified']}


def bundle(stage, result, prior):
    root = stage.parent
    guard = root / 'guarded-history-fill'
    position = root / 'position-search'
    old = root / 'parser-block-placement'
    replay = root / 'parser-spill-attribution/replay'
    original = old / 'placed-native'
    previous = load(Path(prior['qualified_report']).with_name('build-pins.json'))
    source = guard / 'scalar-parser.clif'
    pins = {
        'baseline': {'object': digest(old / 'placed/program.o'), 'worker': digest(old / 'placed/worker'),
                     'code': digest(original / 'region.bin'), 'relocs': digest(original / 'region.relocs')},
        'tool': digest(replay / 'target/release/mech-profiled-block-replay'),
        'source_ir': digest(source),
        'dispatch': {'ir': digest(position / 'dispatch.clif'), 'code': digest(position / 'dispatch-native/region.bin'),
                     'relocs': digest(position / 'dispatch-native/region.relocs')},
        'control': digest(Path(prior['worker'])), 'link_inputs': previous['link_inputs'], 'variants': {},
    }
    assert pins['baseline'] == previous['baseline'] and pins['dispatch'] == previous['dispatch']
    assert pins['tool'] == previous['tool']
    assert pins['control'] == previous['variants']['direct-fill']['worker']
    for mode in MODES:
        native, profile = stage / f'{mode}-native', stage / f'{mode}-profile'
        files = {'ir': stage / f'{mode}.clif', 'code': native / 'region.bin', 'relocs': native / 'region.relocs',
                 'expected': profile / 'expected-vcode.txt', 'order': profile / 'order.txt',
                 'object': stage / mode / 'program.o', 'worker': stage / mode / 'worker'}
        pins['variants'][mode] = {role: digest(path) for role, path in files.items()}
    write(result / 'build-pins.json', pins)
    with tarfile.open(result / 'native-inputs.tar.gz', 'w:gz', compresslevel=1) as archive:
        for path, label in (
            (result / 'build-pins.json', 'build-pins.json'),
            (original / 'region.bin', 'original-region/region.bin'),
            (original / 'region.relocs', 'original-region/region.relocs'),
            (source, 'guarded-parser.clif'),
            (guard / 'fuse-fill.py', 'fuse-fill.py'),
            (guard / 'check-link.py', 'check-link.py'),
            (position / 'position-search.py', 'position-search.py'),
            (position / 'check-position.py', 'check-position.py'),
            (position / 'dispatch.clif', 'dispatch.clif'),
            (position / 'append-dispatch.py', 'append-dispatch.py'),
            (position / 'check-dispatch.py', 'check-dispatch.py'),
            (root / 'guarded-suffix-walk/check-fused.py', 'check-fused.py'),
            (replay / 'replace-region.py', 'replace-region.py'),
        ):
            archive.add(path, label)
        for name in ('emit-fast-search.py', 'route-fill.py', 'check-search.py'):
            archive.add(stage / name, name)
        for mode in MODES:
            for name in ('expected-vcode.txt','order.txt'):
                archive.add(stage / f'{mode}-profile' / name, f'{mode}/{name}')
            for name in ('transform','placement'):
                archive.add(stage / f'{mode}-{name}.json', f'{mode}/{name}.json')
    return pins


def main():
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    prior = load(stage / 'starting-qualification.json')
    result = Path(prior['qualified_report']).parent.parent / stage.name
    result.mkdir(exist_ok=True)
    tools = run_path(str(root / 'guarded-history-fill/archive.py'))
    strict_score = run_path(str(lab / 'quality-round/archive-huffman-and-probe-trials.py'))['strict_score']
    raw, exact = {}, {}
    summary = {'screens': {}, 'witnesses': {}, 'previous_seconds': prior['candidate_seconds'],
               'target_seconds': prior['target_seconds']}
    for mode in MODES:
        exact[mode] = tools['verify'](stage, mode, prior, lab)
        observations, times = tools['timings'](stage / f'{mode}-timing', exact[mode], mode, 'parity', 4, 1)
        assert observations['verified'].keys() == {'dickens', 'reymont', 'xml', 'nci'}
        raw[mode] = {'streams': exact[mode], 'screen': observations}
        summary['screens'][mode] = {'seconds': times, 'file_ms': file_ms(observations),
                                    'code_layout': load(stage / mode / 'address-check.json')}
        witness = load(stage / f'{mode}-witness/result.json')
        assert witness['standard']['admitted'] == 605 and witness['standard']['fallbacks'] == 95
        assert witness['all_lengths']['checked_lengths'] == 27_972
        assert sum(witness['indexed_wraps'][k] for k in ('admitted', 'fallbacks')) == 38_880
        summary['witnesses'][mode] = witness
    mode = 'wide'
    fixtures, fixture_times = tools['timings'](stage / f'{mode}-full-fixtures', exact[mode], mode, 'incumbent', 81, 3)
    silesia, times = tools['timings'](stage / f'{mode}-full-silesia', exact[mode], mode, 'parity', 12, 1)
    raw['full'] = {'fixtures': fixtures, 'silesia': silesia}
    full = {
        'variant': mode, 'fixture_seconds': fixture_times, 'silesia_seconds': times,
        'fixtures': {role: strict_score(fixtures, role) for role in ('candidate', 'incumbent')},
        'silesia': {role: strict_score(silesia, role) for role in ('candidate', 'parity')},
        'file_ms': file_ms(silesia),
    }
    summary['full'] = full
    summary['new_absolute_best'] = (
        times['pooled']['candidate'] < prior['candidate_seconds']
        and all(times[way]['candidate'] < times[way]['parity'] for way in ('forward', 'reverse'))
        and len(full['fixtures']['candidate']['wins_both_directions_and_size']) == 81
    )
    summary['pins'] = bundle(stage, result, prior)
    for name in ('archive.py', 'replay.py', 'emit.sh', 'link-and-screen.sh', 'qualify.sh'):
        copyfile(stage / name, result / name)
    write(result / 'summary.json', summary)
    with gzip.open(result / 'observations.json.gz', 'wt', compresslevel=1) as stream:
        json.dump(raw, stream)
    print(result)


if __name__ == '__main__':
    main()
