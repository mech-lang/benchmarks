"""Rebuild the exact late search optimization from the pinned Cranelift worker."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from subprocess import run
import sys
import tarfile


def check(path, expected):
    assert sha256(path.read_bytes()).hexdigest() == expected, path


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('directory', type=Path)
    for name in ('base', 'compiled-parser', 'host', 'runtime', 'allocator'):
        cli.add_argument(f'--{name}', type=Path, required=True)
    args = cli.parse_args()
    work = args.directory.resolve()
    work.mkdir()
    with tarfile.open(Path(__file__).with_name('native-inputs.tar.gz')) as f:
        f.extractall(work,filter='data')
    pins = json.loads((work/'build-pins.json').read_text())
    baseline = args.base
    check(baseline/'program.o', pins['base']['object'])
    check(baseline/'worker', pins['base']['worker'])
    for role in ('host','runtime','allocator'):
        check(getattr(args,role), pins['link_inputs'][role])
    for name, identity in pins['inputs'].items():
        check(work/name, identity)
    python = [sys.executable,'-B']
    transformed = work/'compiled-parser'
    with (work/'transform.json').open('w') as result:
        run([*python, work/'fold-emitted-shift-masks.py', args.compiled_parser, work/'append-plan.json',
             work/'writer-pins.json', transformed, work/'replace-region.py', '--search-flags'],
            stdout=result, check=True)
    assert (work/'transform.json').read_bytes() == (work/'expected-transform.json').read_bytes()
    layout = json.loads((work/'object-report.json').read_text())
    source = (baseline/'program.o').read_bytes()
    lookup = run_path(str(work/'replace-region.py'))['locate_sections_and_symbols']
    text, _, _ = lookup(source)
    at = text[2]+layout['body_offset']
    prior = (args.compiled_parser/'region.bin').read_bytes()
    replacement = (transformed/'region.bin').read_bytes()
    assert source[at:at+len(prior)] == prior and len(replacement)==len(prior)
    obj = work/'program.o'
    obj.write_bytes(source[:at]+replacement+source[at+len(prior):])
    worker = work/'worker'
    [(mode,expected)] = pins['variants'].items()
    check(obj,expected['object'])
    run(['/usr/bin/clang','-arch','arm64','-mmacosx-version-min=15.0','-Wl,-dead_strip',
         args.host,args.runtime,obj,args.allocator,'-o',worker],check=True)
    check(worker,expected['worker'])
    with (work/'link-check.json').open('w') as stream:
        run([*python,work/'check-shift-only.py',baseline,work,work/'transform.json',
             work/'object-report.json',work/'replace-region.py',work/'check-anchor.py',work/'check-link.py'],
            stdout=stream,check=True)
    result={'variant':mode,**expected}
    (work/'replay-hashes.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__ == '__main__':
    main()
