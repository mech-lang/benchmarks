"""Rebuild the parser at the address-preserving layout from its archive."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run
import sys
import tarfile


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check(path, hash_):
    assert digest(path) == hash_, path


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--tool', type=Path, required=True)
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--previous-worker', type=Path, required=True)
    parser.add_argument('--host', type=Path, required=True)
    parser.add_argument('--runtime', type=Path, required=True)
    parser.add_argument('--allocator', type=Path, required=True)
    args = parser.parse_args()
    folder = args.directory.resolve()
    folder.mkdir()
    with tarfile.open(Path(__file__).with_name('stable-native-inputs.tar.gz')) as archive:
        archive.extractall(folder, filter='data')
    recipe = json.loads((folder / 'stable-pins.json').read_text())
    pins, variant = recipe['geometry'], recipe['scalar']
    for file, key in ((args.baseline, 'baseline_object'), (args.previous_worker, 'baseline_worker'),
                      (folder / 'baseline-region/region.bin', 'baseline_code'),
                      (folder / 'baseline-region/region.relocs', 'baseline_relocations')):
        check(file, pins[key])
    check(args.tool, recipe['tool'])
    inputs = {Path(path).name: hash_ for path, hash_ in recipe['links'].items()}
    for file, name in ((args.host, 'fixture-host.o'), (args.runtime, 'fixture-mech.a'),
                       (args.allocator, 'mimalloc-2.1.7.o')):
        check(file, inputs[name])
    profile = folder / 'profile'
    check(profile / 'order.txt', variant['placement'])
    check(profile / 'expected-vcode.txt', variant['lowered'])
    source = folder / 'regenerated.clif'
    run([sys.executable, '-B', folder / 'fuse-fill.py', folder / 'captured-parser.clif', source], check=True)
    check(source, variant['ir'])
    native = folder / 'native'
    run([args.tool, source, native, 'lower-placed', profile], check=True)
    check(native / 'region.bin', variant['region'])
    check(native / 'region.relocs', variant['relocations'])
    obj = folder / 'program.o'
    tools = folder / 'replace-region.py'
    run([sys.executable, '-B', folder / 'append-parser.py', args.baseline, folder / 'baseline-region',
         native, obj, '--object-tools', tools], check=True)
    worker = folder / 'worker'
    run(['/usr/bin/clang', '-arch', 'arm64', '-mmacosx-version-min=15.0', '-Wl,-dead_strip',
         args.host, args.runtime, obj, args.allocator, '-o', worker], check=True)
    check(obj, pins['candidate_object'])
    check(worker, pins['candidate_worker'])
    run([sys.executable, '-B', folder / 'check-link.py', args.baseline, args.previous_worker, worker,
         '--object-tools', tools], check=True)
    result = {'variant': 'scalar-stable', 'object': digest(obj), 'worker': digest(worker), 'tool': digest(args.tool)}
    (folder / 'replay-hashes.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
