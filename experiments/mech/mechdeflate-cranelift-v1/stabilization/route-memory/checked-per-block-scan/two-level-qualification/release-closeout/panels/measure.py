"""Development measurements only. No import path into the release scores."""
import csv
import hashlib
import itertools
import json
import os
from pathlib import Path
from random import Random
from statistics import median
import subprocess
import sys

from support import blob, checked, read, require, same, sha, write
from references import CORPUS

HERE = Path(__file__).parent.resolve()
DURATIONS = ('mech_reuse','mech_fresh','c_reuse','c_fresh')
ORACLE = 'd0841eb2b69e17264aa2b7b1ed4dc746b47855c7ebdf3213f7ff44071062acc6'
ARMS = (0,1,3,2)


def cases(stage,suite):
    if suite in ('fixtures','stress'):
        for x in read(stage/'fixtures.json'):
            if suite=='stress' and x['name'] not in {
                'prefix-random-33027','prefix-random-4096','16384-distribution-change',
                'prefix-random-16384','prefix-random-8192'}:
                continue
            raw = checked(Path(x['input']),x['input_sha256']).read_bytes()
            prefix = Path(x['prefix']).read_bytes()
            same((len(raw),len(prefix)),(x['input_bytes'],x['prefix_bytes']),'case lengths')
            yield 'fixtures',x['name'],raw,prefix,x['capacity']
        if suite=='fixtures':
            return
    corpus = stage/'silesia'
    files = read(checked(corpus/'corpus.json',CORPUS))['files']
    if suite in ('stress','corpus'):
        for name,x in sorted(files.items()):
            if suite=='stress' and name!='x-ray':
                continue
            data = checked(corpus/name,x['sha256']).read_bytes()
            yield 'silesia',name,data,b'',len(data)+len(data)//4+1024
        return
    points = [65536,131071,131072,131073,262143,262144,262145,1048575,1048576,1048577]
    inputs = {}
    for name,x in sorted(files.items()):
        with checked(corpus/name,x['sha256']).open('rb') as f:
            f.seek(x['bytes']//2-65536)
            inputs[name] = f.read(max(points))
            same(len(inputs[name]),max(points),'excerpt')
    if suite=='sizes':
        visits = list(itertools.product(inputs,points))
        Random(2026121706).shuffle(visits)
        for name,n in visits:
            yield 'sizes',name,inputs[name][:n],b'',2*n+512
        return
    same(suite,'extra','panel')
    for name,raw in inputs.items():
        yield 'excerpts',name,raw[:131072],b'',2*131072+512
    rng = Random(1712202606)
    for i,n in enumerate([7,31,129,257,511,1025,4095,4097,16383,32769,65535,131073]):
        raw = rng.randbytes(n)
        repeat = (rng.randbytes(17)*(n//17+1))[:n]
        shift = raw[:n//2]+b'z'*(n-n//2)
        for j,(label,data) in enumerate(zip(('uniform','repeat','shift'),(raw,repeat,shift))):
            yield 'synthetic',label+'-'+str(n),data,bytes(range((3*i+j)%5)),2*n+512


def check(path,row,expected):
    lines = iter(path.read_text().splitlines())
    def nextrow(tag):
        actual,*fields = next(lines).split()
        same(actual,tag,'record')
        return fields
    numer,denom = map(int,nextrow('clock'))
    same((numer,denom),(125,3),'timebase')
    startup = {}
    sizes = [None]*4
    for j in ARMS:
        a,ticks,size = map(int,nextrow('context-to-answer'))
        same(a,(j+row['offset'])%4,'first order')
        require(ticks>0 and size>0,'first latency')
        sizes[a] = size
        startup[DURATIONS[a]+'_startup_ns'] = ticks*numer/denom
    samples = [[] for _ in ARMS]
    streams = {}
    order = []
    n = min(512,max(1,32768//(row['bytes']+1)))
    for phase in range(2):
        for j in ARMS:
            p,a,digest,src,prefix = nextrow('verify')
            a = int(a)
            same((int(p),a,src,prefix),(phase,(j+row['offset'])%4,row['input'],row['prefix']),'invariants')
            kind = ('mech','c')[a//2]
            same(streams.setdefault(kind,digest),digest,'stream stability')
            if expected:
                same((digest,sizes[a]),(expected[kind+'_sha'],int(expected[kind+'_bytes'])),'stream '+kind)
        if phase:
            break
        for r in range(row['rounds']):
            seq = []
            for k,j in enumerate(ARMS):
                block,pos,a,calls,size,ticks = map(int,nextrow('batch'))
                same((block,pos,a,calls),(r,k,(j+r+row['offset'])%4,n),'schedule')
                same(size,(sizes[a]+row['prefix_bytes'])*calls,'total bytes')
                require(ticks>0,'zero batch')
                samples[a].append(ticks*numer/(denom*calls))
                seq.append(a)
            order.append(seq)
    rss, = map(int,nextrow('peak'))
    require(rss>0 and next(lines,None) is None,'peak or record inventory')
    med = list(map(median,samples))
    result = dict(row,**startup,peak_process_bytes=rss,mech_bytes=sizes[0],c_bytes=sizes[2],
                  mech_sha=streams['mech'],c_sha=streams['c'],**dict(zip(DURATIONS,med)))
    for i,key in enumerate(('reuse','fresh')):
        result[key] = med[i]/med[i+2]
        for first in (True,False):
            rows = [j for j,seq in enumerate(order) if (seq.index(i)<seq.index(i+2))==first]
            same(len(rows),len(order)//2,'order balance')
            result[key+('_mech_first' if first else '_c_first')] = (
                median(samples[i][j] for j in rows)/median(samples[i+2][j] for j in rows))
    return result


def run(binary,stage,oracle,output,suite,level):
    with checked(oracle,ORACLE).open() as f:
        streams = {(int(r['level']),r['suite'],r['case']):r for r in csv.DictReader(f)}
    same(len(streams),186,'frozen outputs')
    output.mkdir()
    plan = []
    for i,(group,name,raw,pre,cap) in enumerate(cases(stage,suite)):
        plan.append(dict(level=level,group=group,name=name,bytes=len(raw),prefix_bytes=len(pre),cap=cap,
                         input=blob(raw),prefix=blob(pre),rounds=12 if group!='silesia' or suite=='stress' else 4,offset=i%4))
    same(len(plan),dict(stress=6,corpus=12,fixtures=81,extra=48,sizes=120)[suite],'workload count')
    identity = sha(binary)
    write(output/'plan.json',dict(purpose='development',sha256=identity,path=str(binary),oracle=ORACLE,
                                  version=2,timer='mach_absolute_time',driver=sha(Path(__file__)),cases=plan))
    results = []
    for i,(row,(_,_,src,pre,cap)) in enumerate(zip(plan,cases(stage,suite),strict=True)):
        key = (level,row['group'],row['name'])
        reference = streams[key] if row['group'] in ('fixtures','silesia') else None
        args = [str(binary),*map(str,(level,len(src),len(pre),cap,row['rounds'],i%4))]
        path = output/f'{i}.raw'
        with path.open('xb') as out, (output/f'{i}.stderr').open('xb') as err:
            subprocess.run(args,input=src+pre,stdout=out,stderr=err,check=True)
        result = check(path,row,reference)
        results.append(result)
        print(i,row['name'],'reuse %.4f fresh %.4f'%(result['reuse'],result['fresh']),flush=True)
    checked(binary,identity)
    with (output/'medians.csv').open('x') as out:
        w = csv.DictWriter(out,fieldnames=list(results[0]))
        w.writeheader()
        w.writerows(results)
    for k in ('reuse','fresh'):
        print(k,sum(r[k]<1 for r in results),'of',len(results),'split',sum(
            (r[k+'_mech_first']<1)!=(r[k+'_c_first']<1) for r in results))


if __name__=='__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:5]),sys.argv[5],int(sys.argv[6]))
