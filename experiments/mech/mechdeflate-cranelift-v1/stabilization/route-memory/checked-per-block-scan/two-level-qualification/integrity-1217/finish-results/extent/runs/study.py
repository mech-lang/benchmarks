"""Balanced comparison with the frozen protocol and the pinned transfer cases."""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(os.environ['NB'])/'integrity-1217/matched'))
from protocol import book,freeze,collect,load,same,sha
from report import report
from run import stream_check
from data import samples,CONTROL
base=Path(__file__).resolve().parent
trials=base.parent/'trials'
work=Path(os.environ['WORK'])
def inputs():
    n=0
    for row in samples(Path(os.environ['BRIEF']),work/'level6'):
        n+=1
        yield row
    same(n,273,'inventory')
mode=sys.argv[1]
names={'A':trials/'after-base-link','B':trials/'extent-link'}
ids={'A':CONTROL,'B':sys.argv[2]}
workers={k:book(path,ids[k]) for k,path in names.items()}
if mode in ('before','after'):
    for arm in names:
        stream_check("capture",names[arm],ids[arm],inputs,base/(mode+'-'+arm),("mech","c"),False)
    sys.exit()
for key,seed in (("first",20261221),("second",20261222)):
    folder=base/key
    dest=base/(key+'.pin')
    if mode=='plan':
        h=freeze(folder,workers,inputs(),"history-extent-"+key,False,seed)
        with dest.open('x') as f:f.write(h+'\n')
        print(key,h,flush=True)
        continue
    pin=dest.read_text().strip()
    plan=load(folder/'plan.json',pin)
    same([plan['dataset'],plan['workers'],plan['seed']],["history-extent-"+key,workers,seed],"frozen control")
    if mode=='collect':
        collect(folder,pin,names,inputs())
    elif mode=='replay':
        report(folder,pin,[m for m,s,p in inputs()],base/(key+"-report"))
    else:raise ValueError(mode)
