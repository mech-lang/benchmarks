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
    cli.add_argument('mode', choices=('continuations', 'stack-copies', 'forwarded', 'direct', 'split', 'word-stores'))
    for name in ('tool', 'baseline', 'baseline-worker', 'control', 'host', 'runtime', 'allocator'):
        cli.add_argument(f'--{name}', type=Path, required=True)
    args = cli.parse_args()
    work = args.directory.resolve()
    work.mkdir()
    with tarfile.open(Path(__file__).with_name('native-inputs.tar.gz')) as archive:
        archive.extractall(work, filter='data')
    pins = json.loads((work / 'build-pins.json').read_text())
    mode = args.mode
    observed = pins['variants'][mode]
    profile = work / mode
    original = work / 'original-region'
    baseline = pins['baseline']
    check(args.tool, pins['tool'])
    check(args.baseline, baseline['object'])
    check(args.baseline_worker, baseline['worker'])
    check(args.control, pins['control'])
    check(original / 'region.bin', baseline['code'])
    check(original / 'region.relocs', baseline['relocs'])
    links = {Path(path).name: key for path, key in pins['link_inputs'].items()}
    for name, path in [('fixture-host.o', args.host), ('fixture-mech.a', args.runtime),
                       ('mimalloc-2.1.7.o', args.allocator)]:
        check(path, links[name])
    check(profile / 'expected-vcode.txt', observed['expected'])
    check(profile / 'order.txt', observed['order'])
    source, generated = work / 'admitted-parser.clif', work / 'parser.clif'
    borrow_map = work / 'borrowed-transform.json'
    check(source, pins['source_ir'])
    check(borrow_map, pins['borrow_map'])
    python = [sys.executable, '-B']
    witness = work / 'generated-witness-map.json'
    args_for = {
        'continuations': ('forward-context.py', []),
        'stack-copies': ('forward-context.py', ['--stack-copies']),
        'forwarded': ('forward-context.py', ['--wide']),
        'word-stores': ('word-store-trial.py', ['--coalesce', work / 'coalesce-output.py']),
    }
    branch_options = ['--borrow-generator', work / 'borrow-search.py',
                      '--fill-generator', work / 'fuse-fill.py',
                      '--forwarder', work / 'forward-context.py']
    if mode == 'split':
        branch_options.append('--split')
    variant, options = args_for.get(mode, ('match-branches.py', branch_options))
    transformed = work / 'generated-transform.json'
    with transformed.open('w') as out:
        run([*python, work / variant, source, generated, '--borrow-map', borrow_map,
             '--witness-map', witness, *options], stdout=out, check=True)
    assert json.loads(transformed.read_text()) == json.loads((profile / 'transform.json').read_text())
    assert witness.read_bytes() == (profile / 'witness-map.json').read_bytes()
    check(generated, observed['ir'])
    native = work / 'native'
    run([args.tool, generated, native, 'lower-placed', profile], check=True)
    check(native / 'region.bin', observed['code'])
    check(native / 'region.relocs', observed['relocs'])
    if mode == 'continuations':
        result = {'variant': mode, 'code': digest(native / 'region.bin'), 'tool': digest(args.tool)}
        (work / 'replay-hashes.json').write_text(json.dumps(result, indent=2) + '\n')
        print(json.dumps(result, indent=2))
        return
    dispatch = work / 'dispatch'
    check(work / 'dispatch.clif', pins['dispatch']['ir'])
    run([args.tool, work / 'dispatch.clif', dispatch, 'lower-control'], check=True)
    check(dispatch / 'region.bin', pins['dispatch']['code'])
    check(dispatch / 'region.relocs', pins['dispatch']['relocs'])
    helper = work / 'replace-region.py'
    obj = work / 'program.o'
    layout = work / 'object-map.json'
    kernel_ir = work / 'kernel.clif'
    kernel = work / 'kernel-native'
    check(kernel_ir, pins['kernel']['ir'])
    run([args.tool, kernel_ir, kernel, 'lower-inspect'], check=True)
    check(kernel / 'region.bin', pins['kernel']['code'])
    check(kernel / 'region.relocs', pins['kernel']['relocs'])
    anchor = work / 'qualified-layout.json'
    check(anchor, pins['qualified_layout'])
    with layout.open('w') as out:
        run([*python, work / 'append-kernel.py', args.baseline, original, native, dispatch, kernel,
             obj, '--object-tools', helper, '--anchor', anchor], stdout=out, check=True)
    check(obj, observed['object'])
    worker = work / 'worker'
    run(['/usr/bin/clang', '-arch', 'arm64', '-mmacosx-version-min=15.0', '-Wl,-dead_strip',
         args.host, args.runtime, obj, args.allocator, '-o', worker], check=True)
    check(worker, observed['worker'])
    run([*python, work / 'check-dispatch.py', args.baseline, args.baseline_worker,
         obj, worker, layout, '--object-tools', helper, '--link-tools', work / 'check-link.py'], check=True)
    with (work / 'anchor-check.json').open('w') as out:
        run([*python, work / 'check-anchor.py', args.control, worker, dispatch / 'region.bin',
             '--link-tools', work / 'check-link.py'], stdout=out, check=True)
    result = {'variant': mode, 'object': digest(obj), 'worker': digest(worker), 'tool': digest(args.tool)}
    (work / 'replay-hashes.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
