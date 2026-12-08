"""Save paired and full Level 6 search timings with guarded build inputs."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
import tarfile


def load(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pins_and_archive(stage, root, report, modes):
    previous = root / 'guarded-history-fill'
    replay = root / 'parser-spill-attribution/replay'
    qualified = root / 'parser-block-placement'
    prior = Path(load(stage / 'starting-qualification.json')['qualified_report']).parent.parent
    placement_path = prior / 'guarded-history-fill/stable-pins.json'
    shared = load(placement_path)
    identity = {
        'baseline': dict(
            object=digest(qualified / 'placed/program.o'),
            worker=digest(qualified / 'placed/worker'),
            code=digest(qualified / 'placed-native/region.bin'),
            relocs=digest(qualified / 'placed-native/region.relocs'),
        ),
        'paired_worker': digest(previous / 'scalar-stable/worker'),
        'tool': digest(replay / 'target/release/mech-profiled-block-replay'),
        'link_inputs': shared['links'],
        'guarded_ir': digest(previous / 'scalar-parser.clif'),
        'variants': {},
    }
    assert identity['baseline']['object'] == shared['geometry']['baseline_object']
    assert identity['baseline']['worker'] == shared['geometry']['baseline_worker']
    assert identity['paired_worker'] == shared['geometry']['candidate_worker']
    assert identity['tool'] == shared['tool']
    for mode in modes:
        identity['variants'][mode] = dict(
            ir=digest(stage / f'{mode}.clif'),
            code=digest(stage / f'{mode}-native/region.bin'),
            relocs=digest(stage / f'{mode}-native/region.relocs'),
            expected=digest(stage / f'{mode}-profile/expected-vcode.txt'),
            order=digest(stage / f'{mode}-profile/order.txt'),
            object=digest(stage / mode / 'program.o'),
            worker=digest(stage / mode / 'worker'),
        )
    (report / 'build-pins.json').write_text(json.dumps(identity, indent=2) + '\n')
    with tarfile.open(report / 'native-inputs.tar.gz', 'w:gz', compresslevel=1) as archive:
        for src, label in (
            (report / 'build-pins.json', 'build-pins.json'),
            (previous / 'scalar-parser.clif', 'guarded-parser.clif'),
            (previous / 'fuse-fill.py', 'fuse-fill.py'),
            (previous / 'append-parser.py', 'append-parser.py'),
            (previous / 'check-link.py', 'check-link.py'),
            (replay / 'replace-region.py', 'replace-region.py'),
            (qualified / 'placed-native/region.bin', 'original-region/region.bin'),
            (qualified / 'placed-native/region.relocs', 'original-region/region.relocs'),
            (stage / 'replace-suffix.py', 'replace-suffix.py'),
            (stage / 'fuse-search.py', 'fuse-search.py'),
            (stage / 'fuse-search-packed.py', 'fuse-search-packed.py'),
            (stage / 'check-fused.py', 'check-fused.py'),
            (stage / 'project-layout.py', 'project-layout.py'),
        ):
            archive.add(src, arcname=label)
        for mode in modes:
            for src, name in (
                (stage / f'{mode}.clif', 'parser.clif'),
                (stage / f'{mode}-profile/order.txt', 'order.txt'),
                (stage / f'{mode}-profile/expected-vcode.txt', 'expected-vcode.txt'),
                (stage / f'{mode}-native/region.bin', 'region.bin'),
                (stage / f'{mode}-native/region.relocs', 'region.relocs'),
                (stage / f'{mode}-transform.json', 'transform.json'),
                (stage / f'{mode}-placement.json', 'placement.json'),
            ):
                archive.add(src, arcname=f'{mode}/{name}')
    return identity


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--full', choices=('fused', 'packed'))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    paired = load(stage / 'source-build.json')
    original = load(stage / 'starting-qualification.json')
    report = Path(original['qualified_report']).parent.parent / stage.name
    report.mkdir(exist_ok=True)
    helpers = run_path(str(root / 'guarded-history-fill/archive.py'))
    prior = load(report.parent / 'guarded-history-fill/stable-comparison.json')
    assert prior['geometry']['candidate_worker'] == digest(Path(paired['worker']))
    all_modes = ('eager','deferred','fused','packed')
    modes = tuple(name for name in all_modes if (stage / f'{name}-timing/reverse.json').is_file())
    raw, screens, verified = {}, {}, {}
    for mode in modes:
        exact = helpers['verify'](stage, mode, paired, lab)
        observations, times = helpers['timings'](stage / f'{mode}-timing', exact, mode, 'parity', 3, 1)
        assert set(observations['verified']) == {'dickens', 'webster', 'xml'}
        verified[mode] = exact
        raw[mode] = {'streams': exact, 'screen': observations}
        screens[mode] = {
            'seconds': times,
            'object': load(stage / mode / 'object-report.json'),
            'addresses': load(stage / mode / 'address-check.json'),
            'file_seconds': {name: {
                direction: {role: value / 1e9 for role, value in observations[direction][name]['median_ns_per_call'].items()}
                for direction in ('forward','reverse')
            } for name in observations['verified']},
        }
    if (report / 'build-pins.json').exists() and set(load(report / 'build-pins.json')['variants']) == set(modes):
        pins = load(report / 'build-pins.json')
        assert (report / 'native-inputs.tar.gz').is_file()
    else:
        pins = pins_and_archive(stage, root, report, modes)
    summary = {'screens': screens, 'pins': pins,
               'prior_qualified_seconds': original['candidate_seconds'], 'target_seconds': original['target_seconds']}
    if args.full:
        mode = args.full
        fixture, _ = helpers['timings'](stage / f'{mode}-full-fixtures', verified[mode], mode, 'incumbent', 81, 3)
        silesia, times = helpers['timings'](stage / f'{mode}-full-silesia', verified[mode], mode, 'parity', 12, 1)
        score = run_path(str(lab / 'quality-round/archive-huffman-and-probe-trials.py'))['strict_score']
        summary['full'] = {
            'variant': mode, 'silesia_seconds': times,
            'fixtures': {actor: score(fixture, actor) for actor in ('candidate','incumbent')},
            'silesia': {actor: score(silesia, actor) for actor in ('candidate','parity')},
        }
        raw['full'] = {'fixtures': fixture, 'silesia': silesia}
    (report / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    with gzip.open(report / 'observations.json.gz', 'wt', compresslevel=1) as handle:
        json.dump(raw, handle)
    for name in ('archive.py','qualify.sh','build-and-screen.sh','verify.py','prior-suffix-samples.json','source-build.json'):
        copyfile(stage / name, report / name)
    for mode in ('fused','packed'):
        path = stage / f'{mode}-witness/result.json'
        if path.is_file():
            copyfile(path, report / f'{mode}-witness.json')
    for mode, data in screens.items():
        print(mode, data['seconds']['pooled'])
    if args.full:
        for key in ('fixtures','silesia'):
            print(key, {a:r['strict_timing_wins'] for a,r in summary['full'][key].items()})
        print('Silesia', summary['full']['silesia_seconds'])


if __name__ == '__main__':
    main()
