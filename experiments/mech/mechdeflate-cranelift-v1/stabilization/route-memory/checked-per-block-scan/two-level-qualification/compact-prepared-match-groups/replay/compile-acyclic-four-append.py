from pathlib import Path
import json, os, shlex, subprocess, sys, time

scratch, source, prior, out=map(Path,sys.argv[1:5])
out.mkdir(exist_ok=True)
files=json.loads((scratch/'acyclic-four-append-edits.json').read_text())
for file,before,after in files:
    path=source/file
    text=path.read_text()
    if after not in text:
        assert text.count(before)==1,file
        path.write_text(text.replace(before,after,1))

def run(name,args,env):
    start=time.monotonic()
    (out/(name+'.command')).write_text(shlex.join(args)+'\n')
    with (out/(name+'.log')).open('wb') as log:
        r=subprocess.run(args,env=env,stdout=log,stderr=subprocess.STDOUT)
    print(name,r.returncode,round(time.monotonic()-start,3),flush=True)
    if r.returncode:
        print((out/(name+'.log')).read_text()[-4500:],flush=True)
        sys.exit(r.returncode)

args=shlex.split((prior/'gpu.command').read_text())
root=Path.cwd()
old='hosts/gpu/src/lib.rs'
assert args.count(old)==1,old
args[args.index(old)]=str(source/'hosts/gpu/src/lib.rs')
args[-1]=str(out/'libmech_gpu.rlib')
env={**os.environ,'CARGO_PKG_VERSION':'0.3.5','CARGO_MANIFEST_DIR':str(source/'hosts/gpu'),'MECH_INLINE_OWNER_RECORDS':'12'}
run('gpu',args,env)

args=shlex.split((prior/'inspect.command').read_text())
args=[('mech_gpu='+str(out/'libmech_gpu.rlib')) if arg.startswith('mech_gpu=') else arg for arg in args]
args[-1]=str(out/'inspect-frontier')
run('inspect',args,env)
