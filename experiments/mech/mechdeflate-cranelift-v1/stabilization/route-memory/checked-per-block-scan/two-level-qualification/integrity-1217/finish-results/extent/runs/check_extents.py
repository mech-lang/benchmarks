"""Regression check. Relabel one import in a private copy for an untimed observer.
Both measured workers, libraries, and their original objects stay byte-identical.
The test fails on missing transfers or missing useful parallel coverage.
"""
import csv, io, json, os, subprocess, sys
from pathlib import Path
sys.path.insert(0,str(Path(os.environ["NB"])/"integrity-1217/matched"))
from streams import identity,verify_reply,packet
from record_io import sha,same,need
from data import samples,CONTROL
base=Path(__file__).resolve().parent
work=Path(os.environ["WORK"])
trial=base.parent/"trials"
out=base/sys.argv[1]
out.mkdir()
def check(tag):
    folder=trial/('after-base-link' if tag=='A' else 'extent-link')
    pin=CONTROL if tag=='A' else (base/'worker.pin').read_text().strip()
    info=identity(folder,pin)
    for k,v in info['inputs'].items():same(sha(Path(k).read_bytes()),v,'changed link input')
    return info
def hook(tag):
    info=check(tag)
    src=next(p for p in info['inputs'] if p.endswith('/6/program.o') or p.endswith('extent1/source.o'))
    obj=out/(tag+'.o')
    binary=out/(tag+'-diagnostic')
    cmd=['/opt/homebrew/opt/llvm/bin/llvm-objcopy','--redefine-sym','_mech_compact_pin_prepared_matches=_observe_pin',src,str(obj)]
    link=info["command"].copy()
    link[link.index(src):link.index(src)+1]=[str(base/'observe.c'),str(obj)]
    link[-1]=str(binary)
    link=[a for a in link if not a.startswith('-Wl,-map,')]
    for command in (cmd,link):subprocess.run(command,check=True)
    (out/(tag+'.json')).write_text(json.dumps(dict(commands=[cmd,link],original=info["inputs"][src],diagnostic=sha(obj.read_bytes()),observer=sha((base/'observe.c').read_bytes()),worker=sha(binary.read_bytes())),indent=2))
    return binary
programs={k:hook(k) for k in 'AB'}
counters=[0,0,0,0]
with (out/'checks.csv').open('x') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['id','study','name','size','input_sha256','prefix_sha256','body_length','body_sha256']+
        [arm+k+str(i) for arm in 'AB' for i in range(3) for k in ['calls','first','last','floor','endfloor']])
    for i,(m,s,p) in enumerate(samples(Path(os.environ['BRIEF']),work/'level6')):
        seen=[]
        for tag,program in programs.items():
            proc=subprocess.run([program,'emit','0'*64],input=packet(m,s,p,i),capture_output=True,check=True)
            frame=io.BytesIO(proc.stdout)
            actual,cap=verify_reply(frame,m,s,p,'mech')
            need(not frame.read(),"trailing bytes")
            vals=list(map(int,proc.stderr.decode().split()))
            same(len(vals),15,'trace shape')
            seen.append(vals)
        a,b=seen
        w.writerow([i,m['study'],m['case'],len(s),m['input_sha256'],m['prefix_sha256'],*actual,*a,*b])
        if a[0] and not b[0]:
            need(not any(b[::5]),"partial suppression")
            counters[0]+=1
            if m['study']=='mixed':counters[1]+=1
        if a[0] and b[0] and a[10] and b[10]:counters[2]+=1
        counters[3]+=1
for k in 'AB':check(k)
print('suppressed, generated suppressed, active full scans, streams',counters)
same(counters[3],273,'coverage')
need(counters[1]>0 and counters[2]>0,'no short spans or no retained full scans')
