"""Preserve the profile, paired timings, and exact worker identities."""
from collections import Counter
from difflib import unified_diff
from hashlib import sha256
import gzip
from itertools import permutations
import json
from pathlib import Path
from runpy import run_path
from shutil import copyfile
from statistics import mean
import struct
from subprocess import check_output
import tarfile


def read(path):
    return json.loads(path.read_text())


def digest(path):
    with path.open('rb') as handle:
        return sha256(handle.read()).hexdigest()


def timings(folder, verification, control, size, cycles):
    data = {name: read(folder / f'{name}.json') for name in ('forward', 'reverse', 'verified', 'pins')}
    assert len(data['verified']) == size and data['pins']['cycles'] == cycles
    if size == 81:
        assert data['pins']['fixture_inventory_sha256'] == verification['fixture_index_sha256']
    else:
        assert data['pins']['corpus_sha256'] == verification['corpus_sha256']
    roles = ('candidate', control, 'libdeflate')
    assert data['pins']['actor_sha256'] == {
        role: verification['worker_sha256'][key]
        for role, key in zip(roles, ('placed', 'incumbent', 'libdeflate'), strict=True)
    }
    wanted = Counter({order: cycles for order in permutations(roles)})
    totals = {}
    for direction in ('forward', 'reverse'):
        records = data[direction]
        assert records.keys() == data['verified'].keys()
        assert all(Counter(tuple(block['order']) for block in row['blocks']) == wanted
                   for row in records.values())
        totals[direction] = {
            role: sum(row['median_ns_per_call'][role] for row in records.values()) / 1e9
            for role in roles
        }
    for case, streams in data['verified'].items():
        expected = (verification['fixtures'][case] if size == 81
                    else verification['silesia'][case]['streams'])
        assert streams['candidate'] == streams[control] == expected['placed']
        assert streams['libdeflate'] == expected['libdeflate']
    totals['pooled'] = {role: mean(totals[direction][role] for direction in ('forward', 'reverse'))
                        for role in roles}
    return data, totals


def code_stats(path):
    code = path.read_bytes()
    words = [word for (word,) in struct.iter_unpack('<I', code)]
    return {
        'bytes': len(code),
        'unconditional_branch_encodings': sum(word & 0xfc000000 == 0x14000000 for word in words),
        'conditional_branch_encodings': sum(word & 0xff000010 == 0x54000000
                                          or word & 0x7e000000 in (0x34000000, 0x36000000) for word in words),
        'code_sha256': sha256(code).hexdigest(),
    }


def package(stage, out, previous, lab):
    vendor = lab.parent / 'compiler/vendor/cranelift-codegen'
    files = (
        'src/machinst/vcode.rs', 'src/isa/aarch64_compilation_options.rs',
        'src/isa/aarch64/mod.rs', 'src/isa/aarch64/cold_epilogues_tests.rs',
    )
    with (out / 'block-placement.patch').open('w') as handle:
        for path in files:
            original = (vendor / path).read_text()
            current = (stage / 'cranelift-codegen' / path).read_text()
            assert original != current
            handle.writelines(unified_diff(original.splitlines(keepends=True),
                                           current.splitlines(keepends=True),
                                           f'a/{path}', f'b/{path}'))
    pins = read(previous / 'native-input-pins.json')
    assert check_output(['git', '-C', lab.parent / 'compiler', 'rev-parse', 'HEAD'],
                        text=True).strip() == pins['vendor_source_commit']
    for name, expected in pins['link_inputs'].items():
        assert digest(Path(name)) == expected
    assert digest(lab / 'silesia-throughput/scan-region-layout/parser/native/program.o') == pins['original_object_sha256']
    pins['patch_sha256'] = digest(out / 'block-placement.patch')
    pins['tool_sha256'] = digest(previous / 'replay/target/release/mech-profiled-block-replay')
    pins['profile_sha256'] = digest(stage / 'profile/order.txt')
    pins['lowered_sha256'] = digest(stage / 'profile/expected-vcode.txt')
    pins['placed_object_sha256'] = digest(stage / 'placed/program.o')
    pins['placed_worker_sha256'] = digest(stage / 'placed/worker')
    (out / 'build-pins.json').write_text(json.dumps(pins, indent=2) + '\n')

    with tarfile.open(out / 'replay-inputs.tar.gz', 'w:gz', compresslevel=1) as archive:
        for name in ('Cargo.toml', 'Cargo.lock', 'src/main.rs', 'prepare-order.py', 'prepare-replay.py',
                     'build-and-link.sh', 'profile/profile.json', 'profile/expected-vcode.txt', 'profile/order.txt',
                     'placed-native/region.bin', 'placed-native/region.relocs'):
            archive.add(stage / name, arcname=name)
        for src, name in (
            (previous / 'replay/captured-parser.clif', 'captured-parser.clif'),
            (previous / 'replay/flow-blend/frequencies.txt', 'source-frequencies.txt'),
            (previous / 'replay/replace-region.py', 'replace-region.py'),
            (previous / 'controller-matches/270983.bin', 'original-region.bin'),
            (previous / 'controller-matches/270983.relocs', 'original-region.relocs'),
            (out / 'block-placement.patch', 'block-placement.patch'),
            (out / 'build-pins.json', 'build-pins.json'),
        ):
            archive.add(src, arcname=name)
    return pins


def main():
    stage = Path(__file__).resolve().parent
    lab = stage.parent.parent
    previous = stage.parent / 'parser-spill-attribution'
    freeze = read(stage / 'starting-qualification.json')
    out = Path(freeze['qualified_report']).parent.parent / stage.name
    out.mkdir(exist_ok=True)
    exact = read(stage / 'verified-placed.json')
    assert len(exact['fixtures']) == 81 and len(exact['silesia']) == 12
    assert sum(row['incumbent'] == row['libdeflate'] for row in exact['fixtures'].values()) == 74
    assert sum(row['incumbent']['bytes'] < row['libdeflate']['bytes'] for row in exact['fixtures'].values()) == 7
    assert all(row['placed'] == row['incumbent'] for row in exact['fixtures'].values())
    assert sum(row['streams']['libdeflate']['bytes'] for row in exact['silesia'].values()) == 67509984
    assert all(row['streams']['placed'] == row['streams']['incumbent'] == row['streams']['libdeflate']
               for row in exact['silesia'].values())
    actors = {'placed': stage / 'placed/worker', 'incumbent': Path(freeze['worker']), 'libdeflate': lab / 'libdeflate'}
    assert {role: digest(path) for role, path in actors.items()} == exact['worker_sha256']
    screen, screen_seconds = timings(stage / 'placed-timing', exact, 'parity', 5, 1)
    packed = {'stream_checks': exact, 'screen': screen}
    summary = {'screen_seconds': screen_seconds, 'profile': read(stage / 'profile/profile.json'),
               'object': read(stage / 'placed/object-report.json'),
               'code': {mode: code_stats(stage / mode / 'region.bin') for mode in ('control-native', 'placed-native')}}
    assert summary['code']['control-native']['code_sha256'] == digest(previous / 'controller-matches/270983.bin')
    assert (stage / 'control-native/region.relocs').read_bytes() == (previous / 'controller-matches/270983.relocs').read_bytes()
    full = (stage / 'placed-full-silesia/reverse.json').exists()
    if full:
        fixture, _ = timings(stage / 'placed-full-fixtures', exact, 'incumbent', 81, 3)
        silesia, times = timings(stage / 'placed-full-silesia', exact, 'parity', 12, 1)
        score = run_path(str(lab / 'quality-round/archive-huffman-and-probe-trials.py'))['strict_score']
        fixture_stats = {role: score(fixture, role) for role in ('candidate', 'incumbent')}
        silesia_stats = {role: score(silesia, role) for role in ('candidate', 'parity')}
        summary['full'] = {
            'fixtures': fixture_stats,
            'silesia': silesia_stats,
            'silesia_seconds': times,
            'ratio': times['pooled']['candidate'] / times['pooled']['libdeflate'],
            'prior_qualified_seconds': freeze['candidate_seconds'],
            'target_seconds': freeze['target_seconds'],
        }
        packed['full'] = {'fixtures': fixture, 'silesia': silesia}
    if not (out / 'replay-inputs.tar.gz').exists():
        summary['build_pins'] = package(stage, out, previous, lab)
    else:
        summary['build_pins'] = read(out / 'build-pins.json')
        assert summary['build_pins']['placed_worker_sha256'] == exact['worker_sha256']['placed']
    (out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    with gzip.open(out / 'observations.json.gz', 'wt', compresslevel=1) as handle:
        json.dump(packed, handle)
    for filename in ('archive.py', 'verify.py', 'qualify.sh', 'starting-qualification.json'):
        copyfile(stage / filename, out / filename)
    print(json.dumps(screen_seconds, indent=2))
    if full:
        for suite in ('fixtures', 'silesia'):
            print(suite, {role: facts['strict_timing_wins'] for role, facts in summary['full'][suite].items()})
        print(json.dumps(summary['full']['silesia_seconds'], indent=2))


if __name__ == '__main__':
    main()
