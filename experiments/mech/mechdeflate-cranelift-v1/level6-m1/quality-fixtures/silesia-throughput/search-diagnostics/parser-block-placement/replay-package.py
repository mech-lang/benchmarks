"""Rebuild the Level 6 worker from the saved Cranelift placement profile."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
from shutil import copytree
from subprocess import check_output, run
import sys
import tarfile


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def checked(path, expected):
    actual = digest(path)
    if actual != expected:
        raise ValueError(f'{path} has SHA-256 {actual}, expected {expected}')


def rebuild_tool(package, compiler, commit):
    revision = check_output(['git', '-C', compiler, 'rev-parse', 'HEAD'], text=True).strip()
    if revision != commit:
        raise ValueError(f'Cranelift checkout is {revision}, expected {commit}')
    vendor = compiler / 'vendor'
    copytree(vendor / 'cranelift-codegen', package / 'cranelift-codegen')
    (package / 'cranelift-codegen-meta').symlink_to(vendor / 'cranelift-codegen-meta', target_is_directory=True)
    with (package / 'block-placement.patch').open('rb') as patch:
        run(['patch', '--batch', '-p1'], stdin=patch, cwd=package / 'cranelift-codegen', check=True)
    manifest = package / 'Cargo.toml'
    relative_regalloc = '../../../compiler/vendor/regalloc2'
    text = manifest.read_text()
    assert text.count(relative_regalloc) == 1
    manifest.write_text(text.replace(relative_regalloc, str(vendor / 'regalloc2')))
    target = Path(os.environ.get('CARGO_TARGET_DIR', package / 'target')).resolve()
    run(['cargo', 'build', '--offline', '--locked', '--release',
         '--target-dir', target, '--manifest-path', manifest],
        env={**os.environ, 'CARGO_INCREMENTAL': '0'}, check=True)
    return target / 'release/mech-profiled-block-replay'


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='new replay directory')
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--host', type=Path, required=True)
    parser.add_argument('--runtime', type=Path, required=True)
    parser.add_argument('--allocator', type=Path, required=True)
    origin = parser.add_mutually_exclusive_group(required=True)
    origin.add_argument('--tool', type=Path, help='existing pinned replay compiler')
    origin.add_argument('--compiler', type=Path, help='checkout of the pinned compiler revision')
    args = parser.parse_args()
    package = args.directory.resolve()
    package.mkdir()
    with tarfile.open(Path(__file__).with_name('replay-inputs.tar.gz')) as archive:
        archive.extractall(package, filter='data')
    pins = json.loads((package / 'build-pins.json').read_text())
    checked(args.baseline, pins['original_object_sha256'])
    link_inputs = {Path(name).name: hash_ for name, hash_ in pins['link_inputs'].items()}
    for path, name in ((args.host, 'fixture-host.o'), (args.runtime, 'fixture-mech.a'),
                       (args.allocator, 'mimalloc-2.1.7.o')):
        checked(path, link_inputs[name])
    checked(package / 'block-placement.patch', pins['patch_sha256'])
    checked(package / 'profile/order.txt', pins['profile_sha256'])
    checked(package / 'profile/expected-vcode.txt', pins['lowered_sha256'])
    if args.tool:
        tool = args.tool.resolve()
        checked(tool, pins['tool_sha256'])
    else:
        tool = rebuild_tool(package, args.compiler.resolve(), pins['vendor_source_commit'])
    rebuilt = package / 'recompiled'
    run([tool, package / 'captured-parser.clif', rebuilt, 'lower-placed', package / 'profile'], check=True)
    for name in ('region.bin', 'region.relocs'):
        assert (rebuilt / name).read_bytes() == (package / 'placed-native' / name).read_bytes()
    native = package / 'program.o'
    run([sys.executable, '-B', package / 'replace-region.py', args.baseline,
         package / 'original-region.bin', package / 'original-region.relocs',
         rebuilt / 'region.bin', rebuilt / 'region.relocs', '_mech_compact_checked_phase_270983', native],
        check=True)
    worker = package / 'worker'
    run(['/usr/bin/clang', '-arch', 'arm64', '-mmacosx-version-min=15.0', '-Wl,-dead_strip',
         args.host, args.runtime, native, args.allocator, '-o', worker], check=True)
    checked(native, pins['placed_object_sha256'])
    checked(worker, pins['placed_worker_sha256'])
    record = {'program': digest(native), 'worker': digest(worker), 'tool': digest(tool)}
    (package / 'replay-hashes.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps(record, indent=2))


if __name__ == '__main__':
    main()
