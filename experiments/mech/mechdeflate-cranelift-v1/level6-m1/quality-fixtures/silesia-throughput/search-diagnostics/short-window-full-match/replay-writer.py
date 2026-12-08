"""Rebuild the full-match probe and its linked writer, then verify hashes."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run
import sys
import tarfile


def check(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest, path


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('directory', type=Path)
    for name in ('tool', 'baseline', 'baseline-worker', 'control', 'host', 'runtime', 'allocator'):
        cli.add_argument(f'--{name}', type=Path, required=True)
    args = cli.parse_args()
    work = args.directory.resolve()
    work.mkdir()
    with tarfile.open(Path(__file__).with_name('writer-inputs.tar.gz')) as bundle:
        bundle.extractall(work, filter='data')
    pins = json.loads((work / 'writer-pins.json').read_text())
    baseline, writer = pins['baseline'], pins['writer']
    original = work / 'original-region'
    for path, digest in (
        (args.tool, pins['tool']), (args.baseline, baseline['object']),
        (args.baseline_worker, baseline['worker']), (args.control, pins['control']),
        (original / 'region.bin', baseline['code']),
        (original / 'region.relocs', baseline['relocs']),
    ):
        check(path, digest)
    for name, sha in pins['inputs'].items():
        check(work / name, sha)
    links = {Path(name).name: sha for name, sha in pins['link_inputs'].items()}
    for label, path in (('fixture-host.o', args.host), ('fixture-mech.a', args.runtime),
                        ('mimalloc-2.1.7.o', args.allocator)):
        check(path, links[label])
    python = [sys.executable, '-B']
    parser = work / 'writer.clif'
    updated_witness = work / 'changed-witness.json'
    transform = work / 'transform.json'
    with transform.open('w') as out:
        run([*python, work / 'full-match-first.py', work / 'writer-source.clif',
             work / 'writer-source-witness.json', parser, updated_witness,
             '--coalesce', work / 'coalesce-output.py', '--reuse', work / 'word-buffer-reuse.py'],
            stdout=out, check=True)
    assert transform.read_bytes() == (work / 'writer-transform.json').read_bytes()
    assert updated_witness.read_bytes() == (work / 'writer-witness.json').read_bytes()
    check(parser, writer['ir'])

    dispatch, kernel = work / 'dispatch', work / 'kernel-native'
    for role, region, flags in (('dispatch', dispatch, 'lower-control'), ('kernel', kernel, 'lower-inspect')):
        ir = work / f'{role}.clif'
        check(ir, pins[role]['ir'])
        run([args.tool, ir, region, flags], check=True)
        check(region / 'region.bin', pins[role]['code'])
        check(region / 'region.relocs', pins[role]['relocs'])
    native = work / 'native'
    run([args.tool, parser, native, 'lower-placed', work / 'writer-profile'], check=True)
    check(native / 'region.bin', writer['code'])
    check(native / 'region.relocs', writer['relocations'])
    obj, worker, layout = work / 'program.o', work / 'worker', work / 'object-map.json'
    helper, anchor = work / 'replace-region.py', work / 'qualified-layout.json'
    check(anchor, pins['qualified_layout'])
    with layout.open('w') as out:
        run([*python, work / 'append-kernel.py', args.baseline, original, native, dispatch, kernel,
             obj, '--object-tools', helper, '--anchor', anchor], stdout=out, check=True)
    check(obj, writer['object'])
    run(['/usr/bin/clang', '-arch', 'arm64', '-mmacosx-version-min=15.0', '-Wl,-dead_strip',
         args.host, args.runtime, obj, args.allocator, '-o', worker], check=True)
    check(worker, writer['worker'])
    run([*python, work / 'check-dispatch.py', args.baseline, args.baseline_worker, obj, worker, layout,
         '--object-tools', helper, '--link-tools', work / 'check-link.py'], check=True)
    with (work / 'anchor-check.json').open('w') as out:
        run([*python, work / 'check-anchor.py', args.control, worker, dispatch / 'region.bin',
             '--link-tools', work / 'check-link.py'], stdout=out, check=True)
    print(json.dumps({key: writer[key] for key in ('object', 'worker')}, indent=2))


if __name__ == '__main__':
    main()
