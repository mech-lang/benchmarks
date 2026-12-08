"""Replay one native Level 6 variant and verify the linked worker."""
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
    cli.add_argument('mode', choices=('linear', 'kernel', 'packed', 'walking', 'walking-stable'))
    for name in ('tool', 'baseline', 'baseline-worker', 'host', 'runtime', 'allocator'):
        cli.add_argument(f'--{name}', type=Path, required=True)
    args = cli.parse_args()
    work = args.directory.resolve()
    work.mkdir()
    with tarfile.open(Path(__file__).with_name('native-inputs.tar.gz')) as archive:
        archive.extractall(work, filter='data')
    pins = json.loads((work / 'build-pins.json').read_text())
    mode = args.mode
    observed = pins['variants'][mode]
    anchored = mode == 'walking-stable'
    variant = 'walking' if anchored else mode
    profile = work / variant
    original = work / 'original-region'
    baseline = pins['baseline']
    check(args.tool, pins['tool'])
    check(args.baseline, baseline['object'])
    check(args.baseline_worker, baseline['worker'])
    check(original / 'region.bin', baseline['code'])
    check(original / 'region.relocs', baseline['relocs'])
    links = {Path(path).name: key for path, key in pins['link_inputs'].items()}
    for name, path in [('fixture-host.o', args.host), ('fixture-mech.a', args.runtime),
                       ('mimalloc-2.1.7.o', args.allocator)]:
        check(path, links[name])
    check(profile / 'expected-vcode.txt', observed['expected'])
    check(profile / 'order.txt', observed['order'])
    source, generated = work / 'wide-parser.clif', work / 'parser.clif'
    check(source, pins['source_ir'])
    python = [sys.executable, '-B']
    called = variant in ('kernel', 'walking')
    kernel_ir = work / 'kernel.clif'
    options = ['--kernel', kernel_ir] if called else []
    run([*python, work / 'linear-refill.py', source, generated,
         '--mode', variant, '--fill-generator', work / 'fuse-fill.py',
         '--fill-map', work / 'retained-fills.json', *options], check=True)
    check(generated, observed['ir'])
    native = work / 'native'
    run([args.tool, generated, native, 'lower-placed', profile], check=True)
    check(native / 'region.bin', observed['code'])
    check(native / 'region.relocs', observed['relocs'])
    dispatch = work / 'dispatch'
    check(work / 'dispatch.clif', pins['dispatch']['ir'])
    run([args.tool, work / 'dispatch.clif', dispatch, 'lower-control'], check=True)
    check(dispatch / 'region.bin', pins['dispatch']['code'])
    check(dispatch / 'region.relocs', pins['dispatch']['relocs'])
    helper = work / 'replace-region.py'
    obj = work / 'program.o'
    layout = work / 'object-map.json'
    appender = work / 'append-dispatch.py'
    extra = []
    if called:
        appender = work / 'append-kernel.py'
        kernel = work / 'kernel-native'
        check(kernel_ir, observed['kernel_ir'])
        run([args.tool, kernel_ir, kernel, 'lower-inspect'], check=True)
        check(kernel / 'region.bin', observed['kernel_code'])
        check(kernel / 'region.relocs', observed['kernel_relocs'])
        extra.append(kernel)
    anchor = work / 'qualified-layout.json'
    placement = []
    if anchored:
        check(anchor, pins['qualified_layout'])
        placement = ['--anchor', anchor]
    with layout.open('w') as out:
        run([*python, appender, args.baseline, original, native, dispatch, *extra,
             obj, '--object-tools', helper, *placement], stdout=out, check=True)
    check(obj, observed['object'])
    worker = work / 'worker'
    run(['/usr/bin/clang', '-arch', 'arm64', '-mmacosx-version-min=15.0', '-Wl,-dead_strip',
         args.host, args.runtime, obj, args.allocator, '-o', worker], check=True)
    check(worker, observed['worker'])
    run([*python, work / 'check-dispatch.py', args.baseline, args.baseline_worker,
         obj, worker, layout, '--object-tools', helper, '--link-tools', work / 'check-link.py'], check=True)
    result = {'variant': mode, 'object': digest(obj), 'worker': digest(worker), 'tool': digest(args.tool)}
    (work / 'replay-hashes.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
