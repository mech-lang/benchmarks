"""Regenerate and link a profiled Level 6 search experiment from its archive."""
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
    assert digest(path) == expected, path


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('directory', type=Path)
    cli.add_argument('mode', choices=('eager', 'deferred', 'fused', 'packed'))
    cli.add_argument('--tool', type=Path, required=True)
    cli.add_argument('--baseline', type=Path, required=True)
    cli.add_argument('--baseline-worker', type=Path, required=True)
    cli.add_argument('--host', type=Path, required=True)
    cli.add_argument('--runtime', type=Path, required=True)
    cli.add_argument('--allocator', type=Path, required=True)
    args = cli.parse_args()
    directory = args.directory.resolve()
    directory.mkdir()
    with tarfile.open(Path(__file__).with_name('native-inputs.tar.gz')) as archive:
        archive.extractall(directory, filter='data')
    pins = json.loads((directory / 'build-pins.json').read_text())
    key = pins['variants'][args.mode]
    profile = directory / args.mode
    original_region = directory / 'original-region'
    check(args.tool, pins['tool'])
    check(args.baseline, pins['baseline']['object'])
    check(args.baseline_worker, pins['baseline']['worker'])
    check(original_region / 'region.bin', pins['baseline']['code'])
    check(original_region / 'region.relocs', pins['baseline']['relocs'])
    link_inputs = {Path(name).name: hash_ for name, hash_ in pins['link_inputs'].items()}
    for path, name in ((args.host, 'fixture-host.o'), (args.runtime, 'fixture-mech.a'),
                       (args.allocator, 'mimalloc-2.1.7.o')):
        check(path, link_inputs[name])
    check(profile / 'expected-vcode.txt', key['expected'])
    check(profile / 'order.txt', key['order'])
    source = directory / 'guarded-parser.clif'
    check(source, pins['guarded_ir'])
    generators = {'eager':'replace-suffix.py', 'deferred':'replace-suffix.py',
                  'fused':'fuse-search.py', 'packed':'fuse-search-packed.py'}
    generated = directory / 'regenerated.clif'
    options = ['--eager'] if args.mode == 'eager' else []
    run([sys.executable, '-B', directory / generators[args.mode], source, generated,
         '--fill-generator', directory / 'fuse-fill.py', '--source-sha256', pins['guarded_ir'], *options], check=True)
    check(generated, key['ir'])
    native = directory / 'native'
    run([args.tool, generated, native, 'lower-placed', profile], check=True)
    check(native / 'region.bin', key['code'])
    check(native / 'region.relocs', key['relocs'])
    obj = directory / 'program.o'
    helper = directory / 'replace-region.py'
    run([sys.executable, '-B', directory / 'append-parser.py', args.baseline, original_region,
         native, obj, '--object-tools', helper], check=True)
    worker = directory / 'worker'
    run(['/usr/bin/clang', '-arch', 'arm64', '-mmacosx-version-min=15.0', '-Wl,-dead_strip',
         args.host, args.runtime, obj, args.allocator, '-o', worker], check=True)
    check(obj, key['object'])
    check(worker, key['worker'])
    run([sys.executable, '-B', directory / 'check-link.py', args.baseline, args.baseline_worker,
         worker, '--object-tools', helper], check=True)
    output = {'mode': args.mode, 'object': digest(obj), 'worker': digest(worker), 'tool': digest(args.tool)}
    (directory / 'replay-hashes.json').write_text(json.dumps(output, indent=2) + '\n')
    print(json.dumps(output, indent=2))


if __name__ == '__main__':
    main()
