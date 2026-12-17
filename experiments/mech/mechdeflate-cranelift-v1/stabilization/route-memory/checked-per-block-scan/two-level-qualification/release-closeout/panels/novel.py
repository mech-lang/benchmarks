"""One-shot development generalization control. Final qualification has a separate holdout."""
from pathlib import Path
from random import Random
import csv
import json
import os
import subprocess
import sys

from support import blob, checked, read, require, same, sha, write
from . import measure


def workload(seed):
    rng = Random(bytes.fromhex(seed))
    for j,edge in enumerate((512,4096,8192,16384,32768,65536,131072,262144,1048576)):
        for direction in (-1,1):
            n = edge + direction*rng.randrange(2,128)
            src = rng.randbytes(n)
            split = rng.randrange(n//4,3*n//4)
            period = rng.randrange(11,91)
            parts = {
                'noise':src,
                'fragment':src[:split] + (src[:period]*(n//period+1))[:n-split],
                'skew':src.translate(bytes(v % (5+j) for v in range(256))),
            }
            for kind,data in parts.items():
                prefix = rng.randbytes(rng.randrange(1,66))
                same(len(data),n,'source size')
                yield f'{kind}-{n}', data, prefix, 2*n+512


def schedule(a,b):
    return dict(scope='paired development screen only',main=sha(Path(__file__)),reader=sha(Path(measure.__file__)),
                binaries={k:dict(path=str(p),sha=sha(p)) for k,p in [('before',a),('after',b)]},
                cases=54,levels=[12,6],rounds=12,ordering='alternate within input',admission='exact old streams')


def descriptors(spec,seed):
    for j,(name,src,pre,cap) in enumerate(workload(seed)):
        for level in spec['levels']:
            row=dict(level=level,group='unseen',name=name,bytes=len(src),prefix_bytes=len(pre),cap=cap,
                     input=blob(src),prefix=blob(pre),rounds=spec['rounds'],offset=j%4)
            yield row,src,pre


def run(mode,a,b,root):
    require(mode in ('freeze','draw','run','verify'),'operation')
    spec=schedule(a,b)
    pin=root/'protocol.json'
    if mode=='freeze':
        root.mkdir()
        write(pin,spec)
        print('protocol',sha(pin))
        return
    same(read(pin),spec,'frozen cohort')
    seedfile=root/'seed.json'
    if mode=='draw':
        with seedfile.open('x') as sink:
            json.dump(dict(protocol=sha(pin),seed=os.urandom(32).hex()),sink)
            sink.write('\n')
    secret=read(seedfile)
    same(secret['protocol'],sha(pin),'draw')
    manifest=root/'workloads.json'
    rows=[r for r,_,_ in descriptors(spec,secret['seed'])]
    same(len(rows),spec['cases']*len(spec['levels']),'cases')
    if mode=='draw':
        require(not manifest.exists(),'new inputs only')
        write(manifest,rows)
        print('frozen inputs',sha(manifest))
        return
    same(read(manifest),rows,'inputs')
    require(len(sys.argv)==7 and sha(pin)==sys.argv[5] and sha(manifest)==sys.argv[6], 'external freeze')
    results=[]
    for i,(row,src,pre) in enumerate(descriptors(spec,secret['seed'])):
        pair={}
        for arm in (('before','after') if (i//2+i%2)%2==0 else ('after','before')):
            actor=spec['binaries'][arm]
            binary=checked(Path(actor['path']),actor['sha'])
            path=root/f'{i}-{arm}.raw'
            err=path.with_suffix('.stderr')
            if mode=='run':
                args=[binary,*map(str,(row[k] for k in ('level','bytes','prefix_bytes','cap','rounds','offset')))]
                with path.open('xb') as out,err.open('xb') as stderr:
                    subprocess.run(args,input=src+pre,stdout=out,stderr=stderr,check=True,timeout=180)
            same(err.read_bytes(),b'','stderr')
            pair[arm]=measure.check(path,row,None)
            checked(binary,actor['sha'])
        for k in ('mech_bytes','mech_sha','c_bytes','c_sha'):
            same(pair['before'][k],pair['after'][k],f'{row["name"]} {k}')
        results.extend(dict(arm=arm,**r) for arm,r in pair.items())
        print(i,row['name'],row['level'],'streams agree',flush=True)
    dest=root/'observations.csv'
    if mode=='run':
        with dest.open('x',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(results[0]))
            w.writeheader()
            w.writerows(results)
    with dest.open() as f:
        same(list(csv.DictReader(f)),[{k:str(v) for k,v in r.items()} for r in results],'observations')
    print('verified',len(results),sha(dest))


if __name__=='__main__':
    run(sys.argv[1],*(Path(x).resolve() for x in sys.argv[2:5]))
