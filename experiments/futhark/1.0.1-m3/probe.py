"""Build the CPU programs and check the shared bounded corpus, without collecting timings."""
import argparse, json, subprocess, sys, hashlib, os
from pathlib import Path
from collections import Counter
import tempfile
import shutil
root=Path('/private/tmp/mech-bench-ac')
sys.path.insert(0,str(root/'tools/qualification'))
from lean_run import CORPUS,FULL,STDIN_BENCHES,sha,energy_output
here=Path(__file__).resolve().parent
clang='/opt/homebrew/opt/llvm@22/bin/clang-22'
sdk='/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk'
def compile_app(fut,src,out):
    out.mkdir(exist_ok=True,parents=True)
    cmd=[str(fut),'multicore','--library','-o',str(out/'program'),str(src)]
    link=[clang,'-O3','-mcpu=apple-m3','-ffp-contract=off','-isysroot',sdk,'-I',str(out),str(here/'futhark.c'),str(out/'program.c'),'-o',str(out/'app'),'-lm','-lpthread']
    for name,command in [('compile',cmd),('link',link)]:
        r=subprocess.run(command,capture_output=True,text=True,cwd=here)
        (out/(name+'.log')).write_text(r.stdout+r.stderr)
        if r.returncode:
            print(src.stem,name,'FAILED',r.stderr[:340],flush=True)
            return
    return dict(binary_sha256=sha(out/'app'),source_sha256=sha(src),generated_c_sha256=sha(out/'program.c'),command=cmd,link=link)
def cases(b):
    return [c for c in json.loads((CORPUS/'manifest.json').read_bytes())['cases'] if c['benchmark']==b]
def test(b,app):
    failures=[]
    results=[]
    for c in cases(b):
        args=[] if b in STDIN_BENCHES else [str(c['n'])]
        with (CORPUS/c['stdin']['path']).open('rb') as inp:
            r=subprocess.run([str(app),*args],stdin=inp,capture_output=True,timeout=60)
        if c['expected_exit']=='nonzero':
            ok=r.returncode>0 and bool(r.stderr)
        else:
            expected=(CORPUS/c['expected']['path']).read_bytes()
            ok=r.returncode==0 and not r.stderr and (energy_output(r.stdout,expected) if b=='nbody' else r.stdout==expected)
        if not ok:failures.append((c['case'],r.returncode,(r.stderr or r.stdout)[:88]))
        results.append(dict(case=c['case'],passed=ok,exit=r.returncode,stdout_sha256=hashlib.sha256(r.stdout).hexdigest()))
    print(app.parent.name,len(results)-len(failures),'/',len(results),'failures',failures[:3],flush=True)
    return results
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('fut',type=Path)
    parser.add_argument('folder')
    parser.add_argument('names',nargs='*')
    args=parser.parse_args()
    for src in sorted((here/'sources').glob('*.fut')):
        if args.names and src.stem not in args.names:continue
        out=here/args.folder/src.stem
        meta=compile_app(args.fut.resolve(),src,out)
        if not meta:continue
        meta['bounded']=test(src.stem.split('-')[0],out/'app')
        (out/'verification.json').write_text(json.dumps(meta,indent=2)+'\n')
