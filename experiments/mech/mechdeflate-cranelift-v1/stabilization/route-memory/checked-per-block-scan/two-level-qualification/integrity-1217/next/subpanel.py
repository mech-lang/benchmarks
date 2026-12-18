"""Independently replay the eight-case development panels from frozen visit manifests."""
import sys,csv
from pathlib import Path
from collections import defaultdict
from math import fsum,log,expm1,isfinite
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from recount import check, load, verify, digest

PLANS={
 'cohort-1':'d35b58dfeeebbc63287bde235ce65ce53cb843ff2d9fd3be6f383795a17d373b',
 'cohort-reserve':'614c2a1357596270d05a2a15d1096e57656868a6722d1fc3dbe55d6e815f4e53',
 'cohort-direct':'c234ae8263de2ff8932deb121df53a8d63a095cac682fa669944b85d0e93e510',
}

def replay(base):
    plan=base/'plan.json'
    check(digest(plan)==PLANS[base.name],'visit plan digest')
    data=load(plan)
    paired=defaultdict(dict)
    clocks={}
    samples=calls=0
    for visit in data['visits']:
        s,d,l=(visit[k] for k in ('session','order','leg'))
        spec=visit['spec']
        name=spec['name']
        path=base/s/(d+'-'+l)/name
        check(load(path/'spec.json')==spec,'changed case')
        times=verify(path,spec,tuple(visit['actors']),data['binding']['workers'],visit['index'])
        logs=[log(x/y) for x,y in zip(times['archive'],times['libdeflate'],strict=True)]
        key=s,d,name
        check(len(logs)==48 and l not in paired[key],'unique complete leg')
        paired[key][l]=fsum(logs)/48
        for slot,worker in spec['workers'].items():
            actor=worker['role']
            ticks=times[actor]
            samples+=len(ticks)
            calls+=len(ticks)*spec['count']
            if name in ('empty','one-stored','seven-stored-prefix') and actor in ('F','roc'):
                clocks[s,d,l,name,actor,slot]=(len(ticks),len(ticks)*spec['count'],min(ticks))
    check(len(clocks)==72 and len(paired)==48 and samples==18432,'coverage')
    with (base/'groups.csv').open() as f:
        for r in csv.DictReader(f):
            k=tuple(r[x] for x in ('session','order','leg','case','actor','slot'))
            check(clocks.pop(k)==tuple(int(r[x]) for x in ('blocks','calls','minimum')),'subgroup')
    check(not clocks,'missing subgroup')
    fails=legs=0
    with (base/'crossed.csv').open() as f:
        for r in csv.DictReader(f):
            vals=paired.pop((r['session'],r['order'],r['case']))
            check(set(vals)=={'A','B'},'both legs required')
            result=100*expm1(fsum(vals.values())/2)
            misses=sum(v>=0 for v in vals.values())
            check(isfinite(result) and abs(float(r['change_percent'])-result)<1e-10,'score')
            check(int(r['leg_misses'])==misses,'leg losses')
            fails+=result>=0
            legs+=misses
    check(not paired,'missing comparisons')
    print(base.name,'calls',calls,'positive intervals',samples,'comparisons below',48-fails,'of 48, individual misses',legs)

if __name__=='__main__':
    for name in PLANS:
        replay(Path(sys.argv[1])/name)
