"""Save and check the position-search timings and native replay inputs."""
from hashlib import sha256
import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
from statistics import mean
import tarfile

MODE = 'position-dispatch'
SCREEN_MODES = ('position', 'near')


def load(path):
    return json.loads(path.read_text())


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def full_verified(stage, fixture_dir, silesia_dir):
    """Reuse the full timing harness's independently inflated streams."""
    exact = load(stage / 'verified-position.json')
    fixtures = load(fixture_dir / 'verified.json')
    corpus = load(silesia_dir / 'verified.json')
    assert fixtures.keys() == exact['fixtures'].keys()
    assert corpus.keys() == exact['silesia'].keys()
    fixture_rows = {}
    corpus_rows = {}
    for name, streams in fixtures.items():
        prior = exact['fixtures'][name]
        assert streams['candidate'] == streams['incumbent'] == prior['position']
        assert streams['libdeflate'] == prior['libdeflate']
        fixture_rows[name] = {**streams, MODE: streams['candidate']}
    for name, streams in corpus.items():
        prior = exact['silesia'][name]['streams']
        assert streams['candidate'] == streams['parity'] == streams['libdeflate'] == prior['position']
        corpus_rows[name] = {'streams': {**streams, 'incumbent': streams['parity'], MODE: streams['candidate']}}
    actors = load(fixture_dir / 'pins.json')['actor_sha256']
    assert actors['candidate'] == digest(stage / MODE / 'worker')
    actors[MODE] = actors.pop('candidate')
    write(stage / f'verified-{MODE}.json', {
        **exact, 'fixtures': fixture_rows, 'silesia': corpus_rows, 'worker_sha256': actors,
    })


def profile_paths(stage, mode):
    profile = stage / f'{mode}-profile'
    native = stage / f'{mode}-native'
    return {
        'ir': stage / f'{mode}.clif', 'code': native / 'region.bin', 'relocs': native / 'region.relocs',
        'expected': profile / 'expected-vcode.txt', 'order': profile / 'order.txt',
    }


def bundle(stage, result):
    root = stage.parent
    base = root / 'parser-block-placement'
    guard = root / 'guarded-history-fill'
    replay = root / 'parser-spill-attribution/replay'
    source = guard / 'scalar-parser.clif'
    previous = load(result.parent / 'guarded-suffix-walk/build-pins.json')
    link_inputs = previous['link_inputs']
    baseline = {
        'object': digest(base / 'placed/program.o'),
        'worker': digest(base / 'placed/worker'),
        'code': digest(base / 'placed-native/region.bin'),
        'relocs': digest(base / 'placed-native/region.relocs'),
    }
    assert baseline == previous['baseline']
    tool = digest(replay / 'target/release/mech-profiled-block-replay')
    assert tool == previous['tool']
    assert digest(source) == previous['guarded_ir']
    pins = {'guarded_ir': digest(source), 'baseline': baseline, 'tool': tool, 'link_inputs': link_inputs,
            'screen_control': digest(root / 'guarded-suffix-walk/fused/worker'),
            'libdeflate_worker': digest(root.parent / 'libdeflate'), 'variants': {}}
    variants = pins['variants']
    for mode in SCREEN_MODES:
        files = profile_paths(stage, mode)
        variants[mode] = {key: digest(path) for key, path in files.items()}
        variants[mode].update(object=digest(stage / mode / 'program.o'), worker=digest(stage / mode / 'worker'))
    variants[MODE] = {
        'dispatch_ir': digest(stage / 'dispatch.clif'),
        'dispatch_code': digest(stage / 'dispatch-native/region.bin'),
        'dispatch_relocs': digest(stage / 'dispatch-native/region.relocs'),
        'object': digest(stage / MODE / 'program.o'), 'worker': digest(stage / MODE / 'worker'),
    }
    write(result / 'build-pins.json', pins)
    with tarfile.open(result / 'native-inputs.tar.gz', 'w:gz', compresslevel=1) as archive:
        for path, label in (
            (result / 'build-pins.json', 'build-pins.json'),
            (base / 'placed-native/region.bin', 'original-region/region.bin'),
            (base / 'placed-native/region.relocs', 'original-region/region.relocs'),
            (source, 'guarded-parser.clif'),
            (guard / 'fuse-fill.py', 'fuse-fill.py'),
            (guard / 'append-parser.py', 'append-parser.py'),
            (guard / 'check-link.py', 'check-link.py'),
            (replay / 'replace-region.py', 'replace-region.py'),
        ):
            archive.add(path, arcname=label)
        for name in ('dispatch.clif', 'position-search.py', 'check-position.py',
                     'append-dispatch.py', 'check-dispatch.py'):
            archive.add(stage / name, arcname=name)
        for mode in SCREEN_MODES:
            files = profile_paths(stage, mode)
            for key in ('expected', 'order'):
                archive.add(files[key], arcname=f'{mode}/{files[key].name}')
            for key in ('placement', 'transform'):
                archive.add(stage / f'{mode}-{key}.json', arcname=f'{mode}/{key}.json')
    return pins


def per_file(observations):
    return {
        name: {
            direction: {role: value / 1e6 for role, value in observations[direction][name]['median_ns_per_call'].items()}
            for direction in ('forward', 'reverse')
        }
        for name in observations['verified']
    }


def main():
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    prior = load(stage / 'starting-qualification.json')
    paired = load(stage / 'source-build.json')
    result = Path(prior['qualified_report']).parent.parent / stage.name
    result.mkdir(exist_ok=True)

    helpers = run_path(str(root / 'guarded-history-fill/archive.py'))
    verify, timings = helpers['verify'], helpers['timings']
    score = run_path(str(lab / 'quality-round/archive-huffman-and-probe-trials.py'))['strict_score']
    raw = {}
    summary = {'screens': {}, 'prior_qualified_seconds': prior['candidate_seconds'], 'target_seconds': prior['target_seconds']}
    for mode in SCREEN_MODES:
        exact = verify(stage, mode, paired, lab)
        observations, totals = timings(stage / f'{mode}-timing', exact, mode, 'parity', 3, 1)
        assert observations['verified'].keys() == {'dickens', 'webster', 'xml'}
        raw[mode] = {'streams': exact, 'screen': observations}
        summary['screens'][mode] = {'seconds': totals, 'file_ms': per_file(observations)}

    fixture_dir, silesia_dir = (stage / f'{MODE}-full-{suite}' for suite in ('fixtures', 'silesia'))
    full_verified(stage, fixture_dir, silesia_dir)
    exact = verify(stage, MODE, prior, lab)
    fixtures, fixture_times = timings(fixture_dir, exact, MODE, 'incumbent', 81, 3)
    silesia, silesia_times = timings(silesia_dir, exact, MODE, 'parity', 12, 1)
    raw['full'] = {'streams': exact, 'fixtures': fixtures, 'silesia': silesia}
    summary['full'] = {
        'variant': MODE, 'fixture_seconds': fixture_times, 'silesia_seconds': silesia_times,
        'fixtures': {role: score(fixtures, role) for role in ('candidate', 'incumbent')},
        'silesia': {role: score(silesia, role) for role in ('candidate', 'parity')},
        'file_ms': per_file(silesia),
        'code_layout': load(stage / MODE / 'address-check.json'),
    }
    times = summary['full']['silesia_seconds']['pooled']
    assert all(times[key] > 0 for key in ('candidate', 'parity', 'libdeflate'))
    summary['new_absolute_best'] = (
        times['candidate'] < prior['candidate_seconds']
        and all(silesia_times[direction]['candidate'] < silesia_times[direction]['parity']
                for direction in ('forward', 'reverse'))
        and len(summary['full']['fixtures']['candidate']['wins_both_directions_and_size']) == 81
    )
    summary['pins'] = bundle(stage, result)
    for name in ('archive.py', 'qualify.sh', 'link-and-screen.sh', 'replay.py'):
        copyfile(stage / name, result / name)
    copyfile(stage / 'near-witness/result.json', result / 'near-witness.json')
    copyfile(stage / 'witness/result.json', result / 'position-witness.json')
    write(result / 'summary.json', summary)
    with gzip.open(result / 'observations.json.gz', 'wt', compresslevel=1) as handle:
        json.dump(raw, handle)
    print(result)


if __name__ == '__main__':
    main()
