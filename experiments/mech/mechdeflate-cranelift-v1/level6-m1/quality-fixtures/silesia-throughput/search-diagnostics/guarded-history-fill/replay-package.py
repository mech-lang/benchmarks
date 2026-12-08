"""Regenerate, emit, and link a guarded history fill from the archived inputs."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run
import sys
import tarfile


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check(path, expected):
    value = digest(path)
    if value != expected:
        raise ValueError(f'{path} has SHA-256 {value}, expected {expected}')


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('directory', type=Path)
    cli.add_argument('variant', choices=('scalar', 'vector', 'isolated-vector'))
    cli.add_argument('--tool', type=Path, required=True)
    cli.add_argument('--baseline', type=Path, required=True)
    cli.add_argument('--host', type=Path, required=True)
    cli.add_argument('--runtime', type=Path, required=True)
    cli.add_argument('--allocator', type=Path, required=True)
    args = cli.parse_args()
    folder = args.directory.resolve()
    folder.mkdir()
    with tarfile.open(Path(__file__).with_name('native-inputs.tar.gz')) as archive:
        archive.extractall(folder, filter='data')
    identity = json.loads((folder / 'build-pins.json').read_text())
    variant = identity['variants'][args.variant]
    check(args.tool, identity['compiler_tool_sha256'])
    check(args.baseline, identity['original_object_sha256'])
    link_inputs = {Path(name).name: hash_ for name, hash_ in identity['link_inputs'].items()}
    for value, key in ((args.host, 'fixture-host.o'), (args.runtime, 'fixture-mech.a'),
                       (args.allocator, 'mimalloc-2.1.7.o')):
        check(value, link_inputs[key])
    profile = folder / args.variant
    check(profile / 'order.txt', variant['placement'])
    check(profile / 'expected-vcode.txt', variant['lowered'])
    original = folder / 'captured-parser.clif'
    regenerated = folder / 'regenerated.clif'
    isolated = args.variant == 'isolated-vector'
    generator = folder / ('vectorize.py' if isolated else 'fuse-fill.py')
    option = ['--packed'] if isolated else ['--vector'] if args.variant == 'vector' else []
    run([sys.executable, '-B', generator, original, regenerated, *option], check=True)
    check(regenerated, variant['ir'])
    native = folder / 'compiled'
    run([args.tool, regenerated, native, 'lower-placed', profile], check=True)
    check(native / 'region.bin', variant['region'])
    check(native / 'region.relocs', variant['relocations'])
    obj = folder / 'program.o'
    run([sys.executable, '-B', folder / 'replace-region.py', args.baseline,
         folder / 'original-region.bin', folder / 'original-region.relocs',
         native / 'region.bin', native / 'region.relocs', '_mech_compact_checked_phase_270983', obj],
        check=True)
    worker = folder / 'worker'
    run(['/usr/bin/clang', '-arch', 'arm64', '-mmacosx-version-min=15.0', '-Wl,-dead_strip',
         args.host, args.runtime, obj, args.allocator, '-o', worker], check=True)
    check(obj, variant['object'])
    check(worker, variant['worker'])
    record = {'variant': args.variant, 'object': digest(obj), 'worker': digest(worker), 'tool': digest(args.tool)}
    (folder / 'replay-hashes.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps(record, indent=2))


if __name__ == '__main__':
    main()
