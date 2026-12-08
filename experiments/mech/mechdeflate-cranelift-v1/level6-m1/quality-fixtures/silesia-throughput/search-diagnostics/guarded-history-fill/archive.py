"""Verify and preserve the guarded history fill comparisons."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import gzip
from itertools import permutations
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
from statistics import mean
import tarfile


def load(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify(stage, mode, freeze, lab):
    exact = load(stage / f'verified-{mode}.json')
    assert len(exact['fixtures']) == 81 and len(exact['silesia']) == 12
    assert sum(row['incumbent'] == row['libdeflate'] for row in exact['fixtures'].values()) == 74
    assert sum(row['incumbent']['bytes'] < row['libdeflate']['bytes'] for row in exact['fixtures'].values()) == 7
    assert all(row[mode] == row['incumbent'] for row in exact['fixtures'].values())
    assert sum(row['streams']['libdeflate']['bytes'] for row in exact['silesia'].values()) == 67_509_984
    assert all(row['streams'][mode] == row['streams']['incumbent'] == row['streams']['libdeflate']
               for row in exact['silesia'].values())
    actors = {mode: stage / mode / 'worker', 'incumbent': Path(freeze['worker']), 'libdeflate': lab / 'libdeflate'}
    assert {role: digest(path) for role, path in actors.items()} == exact['worker_sha256']
    return exact


def timings(folder, exact, mode, control, size, cycles):
    result = {key: load(folder / f'{key}.json') for key in ('forward', 'reverse', 'verified', 'pins')}
    roles = ('candidate', control, 'libdeflate')
    expected = {role: exact['worker_sha256'][name]
                for role, name in zip(roles, (mode, 'incumbent', 'libdeflate'), strict=True)}
    assert result['pins']['actor_sha256'] == expected and result['pins']['cycles'] == cycles
    if size == 81:
        assert result['pins']['fixture_inventory_sha256'] == exact['fixture_index_sha256']
    else:
        assert result['pins']['corpus_sha256'] == exact['corpus_sha256']
    assert len(result['verified']) == size
    rotations = Counter({order: cycles for order in permutations(roles)})
    totals = {}
    for direction in ('forward', 'reverse'):
        data = result[direction]
        assert data.keys() == result['verified'].keys()
        assert all(Counter(tuple(block['order']) for block in row['blocks']) == rotations
                   for row in data.values())
        totals[direction] = {
            role: sum(row['median_ns_per_call'][role] for row in data.values()) / 1e9 for role in roles
        }
    for name, streams in result['verified'].items():
        expected = exact['fixtures'][name] if size == 81 else exact['silesia'][name]['streams']
        assert streams['candidate'] == streams[control] == expected[mode]
        assert streams['libdeflate'] == expected['libdeflate']
    totals['pooled'] = {role: mean(totals[direction][role] for direction in ('forward', 'reverse'))
                        for role in roles}
    return result, totals


def package(stage, out, root, freeze):
    previous = root / 'parser-spill-attribution'
    placed = root / 'parser-block-placement'
    captures = previous / 'controller-matches'
    identity = load(previous / 'native-input-pins.json')
    identity['prior_worker_sha256'] = digest(Path(freeze['worker']))
    identity['compiler_tool_sha256'] = digest(previous / 'replay/target/release/mech-profiled-block-replay')
    identity['variants'] = {}
    for label, path, mode in (
        ('isolated-vector', root / 'vector-history-hashes', 'vector'),
        ('scalar', stage, 'scalar'), ('vector', stage, 'vector'),
    ):
        identity['variants'][label] = {
            'object': digest(path / mode / 'program.o'),
            'worker': digest(path / mode / 'worker'),
            'region': digest(path / f'{mode}-native/region.bin'),
            'relocations': digest(path / f'{mode}-native/region.relocs'),
            'ir': digest(path / f'{mode}-parser.clif'),
            'placement': digest(path / f'{mode}-profile/order.txt'),
            'lowered': digest(path / f'{mode}-profile/expected-vcode.txt'),
        }
    (out / 'build-pins.json').write_text(json.dumps(identity, indent=2) + '\n')
    with tarfile.open(out / 'native-inputs.tar.gz', 'w:gz', compresslevel=1) as archive:
        for source, name in (
            (out / 'build-pins.json', 'build-pins.json'),
            (previous / 'replay/captured-parser.clif', 'captured-parser.clif'),
            (previous / 'replay/replace-region.py', 'replace-region.py'),
            (captures / '270983.bin', 'original-region.bin'),
            (captures / '270983.relocs', 'original-region.relocs'),
            (placed / 'profile/order.txt', 'prior-layout/order.txt'),
            (placed / 'profile/expected-vcode.txt', 'prior-layout/expected-vcode.txt'),
            (root / 'vector-history-hashes/vectorize.py', 'vectorize.py'),
            (root / 'vector-history-hashes/transfer-placement.py', 'transfer-placement.py'),
            (stage / 'fuse-fill.py', 'fuse-fill.py'),
            (stage / 'place-fill.py', 'place-fill.py'),
            (stage / 'check-fill.py', 'check-fill.py'),
        ):
            archive.add(source, arcname=name)
        for label, path, mode in (
            ('isolated-vector', root / 'vector-history-hashes', 'vector'),
            ('scalar', stage, 'scalar'), ('vector', stage, 'vector'),
        ):
            for source, name in (
                (path / f'{mode}-parser.clif', 'parser.clif'),
                (path / f'{mode}-profile/order.txt', 'order.txt'),
                (path / f'{mode}-profile/expected-vcode.txt', 'expected-vcode.txt'),
                (path / f'{mode}-native/region.bin', 'region.bin'),
                (path / f'{mode}-native/region.relocs', 'region.relocs'),
            ):
                archive.add(source, arcname=f'{label}/{name}')
    return identity


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--full', choices=('scalar', 'vector'))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    root = stage.parent
    lab = root.parent
    freeze = load(stage / 'starting-qualification.json')
    out = Path(freeze['qualified_report']).parent.parent / stage.name
    out.mkdir(exist_ok=True)
    raw, screens = {}, {}
    for label, path, mode in (
        ('isolated-vector', root / 'vector-history-hashes', 'vector'),
        ('scalar', stage, 'scalar'), ('vector', stage, 'vector'),
    ):
        exact = verify(path, mode, freeze, lab)
        results, totals = timings(path / f'{mode}-timing', exact, mode, 'parity', 5, 1)
        screens[label] = {'seconds': totals, 'object': load(path / mode / 'object-report.json')}
        raw[label] = {'stream_checks': exact, 'screen': results}
    if (out / 'native-inputs.tar.gz').is_file():
        pins = load(out / 'build-pins.json')
    else:
        pins = package(stage, out, root, freeze)
    summary = {'screens': screens, 'build_pins': pins}
    if args.full:
        mode = args.full
        exact = raw[mode]['stream_checks']
        fixture, _ = timings(stage / f'{mode}-full-fixtures', exact, mode, 'incumbent', 81, 3)
        silesia, times = timings(stage / f'{mode}-full-silesia', exact, mode, 'parity', 12, 1)
        score = run_path(str(lab / 'quality-round/archive-huffman-and-probe-trials.py'))['strict_score']
        summary['full'] = {
            'variant': mode, 'silesia_seconds': times,
            'fixtures': {role: score(fixture, role) for role in ('candidate', 'incumbent')},
            'silesia': {role: score(silesia, role) for role in ('candidate', 'parity')},
            'ratio': times['pooled']['candidate'] / times['pooled']['libdeflate'],
            'previous_seconds': freeze['candidate_seconds'],
            'goal_seconds': freeze['target_seconds'],
        }
        raw['full'] = {'fixtures': fixture, 'silesia': silesia}
    (out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    with gzip.open(out / 'observations.json.gz', 'wt', compresslevel=1) as handle:
        json.dump(raw, handle)
    for name in ('starting-qualification.json', 'archive.py', 'verify.py', 'build-and-screen.sh', 'full.sh'):
        copyfile(stage / name, out / name)
    for label, screen in screens.items():
        print(label, screen['seconds']['pooled'])
    for suite in ('fixtures', 'silesia'):
        if args.full:
            result = summary['full'][suite]
            print(suite, {role: value['strict_timing_wins'] for role, value in result.items()})
    if args.full:
        print(summary['full']['silesia_seconds'])


if __name__ == '__main__':
    main()
