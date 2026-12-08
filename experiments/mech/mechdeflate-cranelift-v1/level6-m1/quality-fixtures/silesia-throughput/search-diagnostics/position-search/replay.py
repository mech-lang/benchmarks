"""Rebuild a measured Cranelift position-search worker from archived inputs."""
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
    cli.add_argument('mode', choices=('position', 'near', 'position-dispatch'))
    for name in ('tool', 'baseline', 'baseline-worker', 'host', 'runtime', 'allocator'):
        cli.add_argument(f'--{name}', type=Path, required=True)
    args = cli.parse_args()
    directory = args.directory.resolve()
    directory.mkdir()
    with tarfile.open(Path(__file__).with_name('native-inputs.tar.gz')) as archive:
        archive.extractall(directory, filter='data')
    pins = json.loads((directory / 'build-pins.json').read_text())
    mode = args.mode
    dispatch = mode == 'position-dispatch'
    variant = 'position' if dispatch else mode
    key = pins['variants'][variant]
    identity = pins['variants'][mode]
    profile, original = directory / variant, directory / 'original-region'
    check(args.tool, pins['tool'])
    check(args.baseline, pins['baseline']['object'])
    check(args.baseline_worker, pins['baseline']['worker'])
    check(original / 'region.bin', pins['baseline']['code'])
    check(original / 'region.relocs', pins['baseline']['relocs'])
    link_inputs = {Path(name).name: hash_ for name, hash_ in pins['link_inputs'].items()}
    for path, name in ((args.host, 'fixture-host.o'), (args.runtime, 'fixture-mech.a'),
                       (args.allocator, 'mimalloc-2.1.7.o')):
        check(path, link_inputs[name])
    check(profile / 'expected-vcode.txt', key['expected'])
    check(profile / 'order.txt', key['order'])
    source = directory / 'guarded-parser.clif'
    ir = directory / 'parser.clif'
    check(source, pins['guarded_ir'])
    flags = ['--near-bound'] if mode == 'near' else []
    python = [sys.executable, '-B']
    run([*python, directory / 'position-search.py', source, ir, '--fill-generator',
         directory / 'fuse-fill.py', '--source-sha256', pins['guarded_ir'], *flags], check=True)
    check(ir, key['ir'])
    parser = directory / 'native'
    run([args.tool, ir, parser, 'lower-placed', profile], check=True)
    check(parser / 'region.bin', key['code'])
    check(parser / 'region.relocs', key['relocs'])
    helper = directory / 'replace-region.py'
    obj = directory / 'program.o'
    assembly = [args.baseline, original, parser]
    if dispatch:
        ir = directory / 'dispatch.clif'
        selector = directory / 'dispatch-native'
        check(ir, identity['dispatch_ir'])
        run([args.tool, ir, selector, 'lower-control'], check=True)
        check(selector / 'region.bin', identity['dispatch_code'])
        check(selector / 'region.relocs', identity['dispatch_relocs'])
        assembly.append(selector)
    report = directory / 'link-report.json'
    with report.open('w') as out:
        script = 'append-dispatch.py' if dispatch else 'append-parser.py'
        run([*python, directory / script, *assembly, obj, '--object-tools', helper],
            stdout=out, check=True)
    check(obj, identity['object'])
    worker = directory / 'worker'
    run(['/usr/bin/clang', '-arch', 'arm64', '-mmacosx-version-min=15.0', '-Wl,-dead_strip',
         args.host, args.runtime, obj, args.allocator, '-o', worker], check=True)
    check(worker, identity['worker'])
    link_tools = directory / 'check-link.py'
    if dispatch:
        run([*python, directory / 'check-dispatch.py', args.baseline, args.baseline_worker,
             obj, worker, report, '--object-tools', helper, '--link-tools', link_tools], check=True)
    else:
        run([*python, link_tools, args.baseline, args.baseline_worker, worker,
             '--object-tools', helper], check=True)
    verified = {'variant': mode, 'worker': digest(worker), 'object': digest(obj), 'tool': digest(args.tool)}
    (directory / 'replay-hashes.json').write_text(json.dumps(verified, indent=2) + '\n')
    print(json.dumps(verified, indent=2))


if __name__ == '__main__':
    main()
