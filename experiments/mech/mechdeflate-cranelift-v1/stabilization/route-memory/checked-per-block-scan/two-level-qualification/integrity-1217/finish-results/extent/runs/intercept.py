import csv,hashlib,json,os,sys,subprocess
from pathlib import Path
from io import BytesIO
sys.path.insert(0,str(Path(os.environ["NB"])/"integrity-1217/matched"))
from datasets import development
from streams import packet,verify_reply
from record_io import need,sha,same
here=Path('next-scan').resolve()
base=Path('trials/after-base-link/identity.json')
info=json.loads(base.read_text())
for path,pin in info["inputs"].items():same(sha(Path(path).read_bytes()),pin,path)
obj=next(file for file in info["inputs"] if file.endswith('/6/program.o'))
cmds=[['/opt/homebrew/opt/llvm/bin/llvm-objcopy','--redefine-sym','_mech_compact_pin_prepared_matches=_observe_pin',obj,str(here/'observe.o')]]
c=info["command"].copy()
c[c.index(obj):c.index(obj)+1]=[str(here/'observe.c'),str(here/'observe.o')]
c[-1]=str(here/'observe')
c=[a for a in c if not a.startswith('-Wl,-map,')]
cmds.append(c)
(here/'diagnose.json').write_text(json.dumps(cmds))
for cmd in cmds:subprocess.run(cmd,check=True)
with (here/'observations.csv').open('x') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['id','study','case','size']+[k+str(i) for i in range(3) for k in ['calls','first','last','floor','endfloor']])
    n=0
    for i,(m,s,p) in enumerate(development(Path(os.environ['BRIEF']),Path(os.environ['WORK'])/'level6')):
        if m["level"]!=6:continue
        proc=subprocess.run([here/'observe','emit','0'*64],input=packet(m,s,p,i),capture_output=True,check=True)
        frame=BytesIO(proc.stdout)
        verify_reply(frame,m,s,p,'mech')
        need(not frame.read(),"trailing bytes")
        a=list(map(int,proc.stderr.decode().split()))
        need(len(a)==15,'trace')
        w.writerow([i,m['study'],m['case'],len(s),*a])
        n+=1
    same(n,261,'coverage')
print(n,'valid streams')
for path,pin in info["inputs"].items():same(sha(Path(path).read_bytes()),pin,path)
