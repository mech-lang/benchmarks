"""Replay the fixed-mask edge against the pinned linked Cranelift worker."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from subprocess import run
import sys
import tarfile


def check(path, expected):
    assert sha256(path.read_bytes()).hexdigest()==expected, path


def main():
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('directory',type=Path)
    for name in ('base','compiled-parser','host','runtime','allocator'):
        cli.add_argument(f'--{name}',type=Path,required=True)
    a=cli.parse_args()
    output=a.directory.resolve()
    output.mkdir()
    with tarfile.open(Path(__file__).with_name('native-inputs.tar.gz')) as archive:
        archive.extractall(output,filter='data')
    pins=json.loads((output/'build-pins.json').read_text())
    for key,name in (('object','program.o'),('worker','worker')):
        check(a.base/name,pins['base'][key])
    for key in ('host','runtime','allocator'):
        check(getattr(a,key),pins['link_inputs'][key])
    for name,identity in pins['inputs'].items():
        check(output/name,identity)
    python=[sys.executable,'-B']
    native=output/'native'
    transform=output/'transform.json'
    with transform.open('w') as stream:
        run([*python,output/'short-match-mask.py',a.compiled_parser,
             output/'allocation-layout.txt',output/'parent-summary.json',
             output/'object-report.json',native,output/'replace-region.py'],stdout=stream,check=True)
    assert transform.read_bytes()==(output/'expected-transform.json').read_bytes()
    before=(a.base/'program.o').read_bytes()
    locate=run_path(str(output/'replace-region.py'))['locate_sections_and_symbols']
    text,_,_=locate(before)
    layout=json.loads((output/'object-report.json').read_text())
    start=text[2]+layout['body_offset']
    original=(a.compiled_parser/'region.bin').read_bytes()
    candidate=(native/'region.bin').read_bytes()
    assert before[start:start+len(original)]==original
    assert not any(before[start+len(original):start+len(candidate)])
    assert (a.compiled_parser/'region.relocs').read_bytes()==(native/'region.relocs').read_bytes()
    obj=output/'program.o'
    worker=output/'worker'
    obj.write_bytes(before[:start]+candidate+before[start+len(candidate):])
    [(mode,expected)]=pins['variants'].items()
    check(obj,expected['object'])
    run(['/usr/bin/clang','-arch','arm64','-mmacosx-version-min=15.0','-Wl,-dead_strip',
         a.host,a.runtime,obj,a.allocator,'-o',worker],check=True)
    check(worker,expected['worker'])
    with (output/'link-check.json').open('w') as stream:
        run([*python,output/'check-shift-only.py',a.base,output,transform,output/'object-report.json',
             output/'replace-region.py',output/'check-anchor.py',output/'check-link.py'],
            stdout=stream,check=True)
    result={'variant':mode,**expected}
    (output/'replay-hashes.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
