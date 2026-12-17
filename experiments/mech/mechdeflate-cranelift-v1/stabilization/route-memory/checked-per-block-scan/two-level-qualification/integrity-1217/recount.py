"""Recount frozen fixture telemetry with Python stdlib only, without executing archived programs."""
from collections import Counter,defaultdict
from pathlib import Path
from hashlib import sha256
from itertools import permutations
from math import log,expm1,fsum
from statistics import median
import csv
import gzip
import json
import sys

PLAN='77d32ec388c96f6014ca9ab59164e77d0a4c3ac3410f1386eb348605f15d93e4'
def check(ok,why):
    if not ok:
        raise ValueError(why)

def load(path):
    return json.loads(path.read_bytes())

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def whole(s):
    n=int(s)
    check(str(n)==s and 0<n<2**64,'nonpositive, overflow or malformed count')
    return n


def verify(path, spec, actors, identities, index):
    with gzip.open(path/'raw.tsv.gz','rt') as input:
        lines=iter(input)
        def take(slot):
            raw=next(lines).split()
            check(raw[0]==slot,'slot')
            return raw[1:]
        def reply(slot, j):
            w=spec['workers'][slot]
            actor,command,n,t,calls,out,wall,size,*spans=take(slot)
            check(actor==w['role'] and command==('W' if j==0 else 'B') and n==str(j),'reply')
            check(out==w['body_sha256'] and whole(size)==w['raw_bytes'],'stream')
            check(whole(wall)>=whole(t),'impossible elapsed time')
            if j==0:
                check(sum(map(whole,spans))==whole(t) and whole(wall)*125>=600000000,'warmup')
            else:
                check(not spans,'multiple intervals per batch')
            check(whole(calls)==spec['count']*max(1,len(spans)),'actual call count')
            return whole(t)
        for a in actors:
            actor=spec['workers'][a]['role']
            check(spec['workers'][a]['binary']==identities[actor],'binary identity')
            check(take(a)==['ready','batch-v2',actor,'125','3'],'timebase')
            check((path/(a+'.stderr')).read_bytes()==b'','stderr')
        for a in actors[::-1] if index%2 else actors:
            reply(a,0)
            reply(a,1)
        times=defaultdict(list)
        order=list(permutations(actors))
        for i in range(48):
            for slot in order[(i+index)%24]:
                times[spec['workers'][slot]['role']].append(reply(slot,i+2))
        for a in actors:
            reply(a,50)
            check(take(a)==['released'],'unreleased result')
        check(next(lines,None) is None,'trailing rows')
    return times


def count(root):
    plan=root/'plan.json'
    check(digest(plan)==PLAN,'frozen manifest')
    frozen=load(plan)
    identities=frozen['binding']['workers']
    groups={}
    pairs=defaultdict(list)
    obs=calls=0
    minima={}
    for step in frozen['steps']:
        session,direction,leg=step['session'],step['order'],step['leg']
        path=root/session/(direction+'-'+leg)/'fixtures'
        actors=('mech-control','mech-experiment','roc','libdeflate')
        if direction=='reverse':
            actors=actors[::-1]
        rows=load(path/'complete.json')['rows']
        check(len(rows)==len(set(name for name,_ in rows))==81,'leg inventory')
        specs=[load(path/name/'spec.json') for name,_ in rows]
        check(sha256(json.dumps(specs,sort_keys=True,allow_nan=False).encode()).hexdigest()==step['cases'],'case plan')
        for pos,((name,pin),spec) in enumerate(zip(rows,specs,strict=True)):
            case=path/name
            check(spec['name']==name and digest(case/'raw.tsv.gz')==pin,'raw file')
            series=verify(case,spec,actors,identities,pos if direction=='forward' else 80-pos)
            ratios=[log(a/b) for a,b in zip(series['archive'],series['libdeflate'],strict=True)]
            pairs[session,direction,name].append(fsum(ratios)/48)
            for slot,w in spec['workers'].items():
                role=w['role']
                v=series[role]
                groups[session,direction,leg,name,role,slot]=(len(v),len(v)*spec['count'],min(v))
                obs+=len(v)
                calls+=len(v)*spec['count']
                minima[role]=min(minima.get(role,min(v)),min(v))
    check((len(groups),len(pairs),obs,calls)==(3888,486,186624,5895936),'global counts')
    with (root/'groups.csv').open() as stream:
        for row in csv.DictReader(stream):
            k=tuple(row[f] for f in ('session','order','leg','case','actor','slot'))
            check(groups.pop(k)==tuple(int(row[f]) for f in ('blocks','calls','minimum')),'secondary tally')
    check(not groups,'incomplete tally')
    misses=Counter()
    leg_misses=0
    with (root/'crossed.csv').open() as stream:
        for r in csv.DictReader(stream):
            v=pairs.pop((r['session'],r['order'],r['case']))
            change=100*expm1(fsum(v)/len(v))
            check(len(v)==2 and abs(float(r['change_percent'])-change)<1e-10,'paired score')
            check(int(r['leg_misses'])==sum(x>=0 for x in v),'leg misses')
            leg_misses+=int(r['leg_misses'])
            if change>=0:
                misses[r['case']]+=1
    check(not pairs,'incomplete score table')
    print('calls',calls,'intervals',obs,'minimum ticks by worker',minima)
    print('verified all 486 paired scores, paired nonwins',sum(misses.values()),'leg nonwins',leg_misses)
    print('nonwins',dict(misses))


if __name__=='__main__':
    count(Path(sys.argv[1]))
