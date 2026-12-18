import json, os, shlex, sys, subprocess, hashlib
from pathlib import Path
src=Path(os.environ['MB'])
deps=Path(os.environ['M'])/'target-closeout/release/deps'
dst=Path('next-scan').resolve()
d=dst/sys.argv[1]
d.mkdir(exist_ok=True)
lines=Path("dev/dev2/standard-build.stderr").read_text().splitlines()
steps=[l.split("`")[1] for l in lines if "Running `" in l and "--crate-name" in l]
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
for i in map(int,sys.argv[2:]):
    a=shlex.split(steps[i].replace(str(src/'target-closeout'),str(deps.parents[1])))
    idx=a.index("--crate-name")-1
    env=dict(v.split('=',1) for v in a[:idx])
    env.pop("CARGO_MAKEFLAGS",None)
    cmd=a[idx:]
    if cmd[cmd.index('--out-dir')+1]!=str(deps):raise ValueError("output")
    cmd[cmd.index('--out-dir')+1]=str(d)
    for j,v in enumerate(cmd):
        if v.startswith(('mech_gpu=','mech=')):cmd[j]=v.split('=')[0]+'='+str(d/Path(v).name)
    cmd.extend(['-Zno-parallel-backend'])
    if i==2:cmd+=['-C','opt-level=1','-C','codegen-units=64','-C','strip=symbols']
    args={"cmd":cmd,"env":env,"cwd":str(src)}
    (d/f'step-{i}.json').write_text(json.dumps(args,indent=2))
    with (d/f'step-{i}.log').open('xb') as f:
        result=subprocess.run(cmd,cwd=src,env=dict(os.environ,**env),stdout=f,stderr=subprocess.STDOUT)
    (d/f'step-{i}.exit').write_text(str(result.returncode)+'\n')
    if result.returncode:
        for line in (d/f'step-{i}.log').read_text().splitlines()[-10:]:
            try:print(json.loads(line).get("rendered",line)[:600])
            except:print(line[:400])
        raise SystemExit(result.returncode)
    print(i,'finished')
