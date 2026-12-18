"""Follow-up schedule using the unmodified registered matched protocol."""
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(os.environ['NB'])/'integrity-1217/matched'))
from protocol import book,freeze,replay,collect,load,development,same,sha
from report import report
from run import stream_check

base=Path("followup").resolve()
trials=Path("trials").resolve()
work=Path(os.environ['WORK'])
def inputs():
    n=0
    for m,s,p in development(Path(os.environ['BRIEF']),work/'level6'):
        if m['level']==6 and m['panel']=="main" and m['study']!="silesia":
            n+=1
            yield m,s,p
    same(n,249,"input count")
names={'base':trials/'after-base-link','stripe':trials/'after-stripe-link'}
ids={n:h for n,h in zip(names,sys.argv[2:],strict=True)}
if sys.argv[1] in ('before','after'):
    for arm in names:
        stream_check("capture",names[arm],ids[arm],inputs,base/(sys.argv[1]+'-'+arm),("mech","c"),False)
    sys.exit()
for key,seed,variant in (("first",20261218,"stripe"),("control",20261219,"base"),("second",20261220,"stripe")):
    workers={"A":book(names["base"],ids["base"]),"B":book(names[variant],ids[variant])}
    pair={"A":names["base"],"B":names[variant]}
    folder=base/key
    dest=base/(key+'.pin')
    if sys.argv[1]=='plan':
        h=freeze(folder,workers,inputs(),"history-stripes-"+key,False,seed)
        with dest.open('x') as f:f.write(h+'\n')
        print(key,h,flush=True)
        continue
    pin=dest.read_text().strip()
    plan=load(folder/'plan.json',pin)
    same([plan['dataset'],plan['workers'],plan['seed']],["history-stripes-"+key,workers,seed],"frozen control")
    if sys.argv[1]=='collect':
        collect(folder,pin,pair,inputs())
    elif sys.argv[1]=='replay':
        report(folder,pin,[m for m,s,p in inputs()],base/(key+"-report"))
    else:raise ValueError(sys.argv[1])
