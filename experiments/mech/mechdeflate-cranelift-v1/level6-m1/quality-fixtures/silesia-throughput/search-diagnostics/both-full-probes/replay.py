"""Rebuild the short numeric phase over the pinned output-writer candidate."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run
import sys
import tarfile


def check(path, expected):
    assert sha256(path.read_bytes()).hexdigest() == expected, path


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('directory', type=Path)
    drivers = cli.add_mutually_exclusive_group(required=True)
    drivers.add_argument('--driver', type=Path)
    drivers.add_argument('--compiler-target', type=Path)
    for name in ('base','base-worker','host','runtime','allocator'):
        cli.add_argument(f'--{name}', type=Path, required=True)
    args = cli.parse_args()
    work = args.directory.resolve()
    work.mkdir()
    with tarfile.open(Path(__file__).with_name('native-inputs.tar.gz')) as bundle:
        bundle.extractall(work, filter='data')
    pins = json.loads((work / 'build-pins.json').read_text())
    python = [sys.executable, '-B']
    if args.driver:
        driver = args.driver.resolve()
        check(driver, pins['driver'])
    else:
        driver = work / 'replay-short'
        run([*python, work / 'build-replay.py', args.compiler_target, driver], check=True)
    check(args.base, pins['base_writer']['object'])
    check(args.base_worker, pins['base_writer']['worker'])
    links = {Path(path).name: sha for path, sha in pins['link_inputs'].items()}
    for name, path in (('fixture-host.o', args.host), ('fixture-mech.a', args.runtime),
                       ('mimalloc-2.1.7.o', args.allocator)):
        check(path, links[name])
    source, original, flags = (
        work / 'mech_compact_numeric_56908_vector.clif', work / 'original-phase.bin',
        work / 'function-flags.txt',
    )
    for path, key in ((source, 'original_ir'), (original, 'original_code'), (flags, 'function_flags')):
        check(path, pins[key])
    baseline = work / 'exact-replay'
    run([driver, 'compile', source, flags, baseline], check=True)
    check(baseline / 'region.bin', pins['original_code'])
    candidate = work / 'short-windows.clif'
    with (work / 'generated-transform.json').open('w') as stream:
        run([*python, work / 'prepare-short-windows.py', source, candidate], stdout=stream, check=True)
    assert (work / 'generated-transform.json').read_bytes() == (work / 'short-windows-transform.json').read_bytes()
    [(mode, expected)] = pins['variants'].items()
    if mode in ('full-match-and-contiguous', 'both-full-probes'):
        bounds = work / 'short-windows-transform.json'
        proved = work / 'short-contiguous.clif'
        proof = work / 'generated-contiguous.json'
        with proof.open('w') as stream:
            run([*python, work / 'prove-contiguous-input-reads.py', candidate, bounds, proved,
                 '--coalesce', work / 'coalesce-output.py'], stdout=stream, check=True)
        assert proof.read_bytes() == (work / 'short-contiguous-transform.json').read_bytes()
        candidate = proved
    check(candidate, expected['ir'])
    native = work / 'native'
    run([driver, 'compile', candidate, flags, native], check=True)
    code = native / 'region.bin'
    check(code, expected['code'])
    obj = work / 'program.o'
    layout = work / 'object-report.json'
    with layout.open('w') as stream:
        run([*python, work / 'patch-short-phase.py', args.base, original, code, obj,
             '--object-tools', work / 'replace-region.py'], stdout=stream, check=True)
    check(obj, expected['object'])
    worker = work / 'worker'
    run(['/usr/bin/clang','-arch','arm64','-mmacosx-version-min=15.0','-Wl,-dead_strip',
         args.host,args.runtime,obj,args.allocator,'-o',worker],check=True)
    check(worker, expected['worker'])
    with (work / 'link-check.json').open('w') as stream:
        run([*python, work / 'check-short-link.py', args.base_worker, worker, code, layout,
             '--link-tools', work / 'check-link.py', '--anchor-tools', work / 'check-anchor.py'],
            stdout=stream, check=True)
    result = {'variant': mode, **{key: expected[key] for key in ('object','worker')}}
    (work / 'replay-hashes.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
