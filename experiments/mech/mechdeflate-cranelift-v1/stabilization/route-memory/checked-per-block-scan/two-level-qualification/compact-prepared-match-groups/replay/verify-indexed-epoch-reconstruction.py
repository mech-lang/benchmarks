from array import array
from hashlib import sha256
from pathlib import Path
import json
import random
from struct import unpack_from
import sys

WINDOW=32768
BUCKET_COUNT=65536
MULTIPLIER=506832829

def keys(data):
    return array('H',((unpack_from('<I',data,p)[0]*MULTIPLIER>>16)&65535
                       for p in range(len(data)-3)))

def rebase(heads):
    return array('H',(max(0,h-WINDOW) for h in heads))

def serial(buckets):
    heads=array('H',[0])*BUCKET_COUNT
    heads[0]=WINDOW
    links=array('H',[0])*len(buckets)
    links[0]=WINDOW
    for position in range(1,len(links)):
        local=position%WINDOW
        if local==0:
            heads=rebase(heads)
        key=buckets[position]
        ordinal=WINDOW+local
        links[position]=ordinal-heads[key]
        heads[key]=ordinal
    return links

def independent(buckets, stride):
    links=array('H',[0])*len(buckets)
    links[0]=WINDOW
    for start in range(0,len(links),stride):
        heads=array('H',[0])*BUCKET_COUNT
        if start==0:
            heads[0]=WINDOW
        else:
            prior=start-WINDOW
            for position in range(max(1,prior),start):
                heads[buckets[position]]=position-prior
        for position in range(max(1,start),min(len(links),start+stride)):
            local=position%WINDOW
            if local==0 and position!=start:
                heads=rebase(heads)
            key=buckets[position]
            ordinal=WINDOW+local
            links[position]=ordinal-heads[key]
            heads[key]=ordinal
    return links

def check(data):
    buckets=keys(data)
    expected=serial(buckets)
    variants={}
    for stride in (2*WINDOW,8*WINDOW):
        out=independent(buckets,stride)
        assert out==expected
        variants[str(stride)]=sha256(out.tobytes()).hexdigest()
    return dict(input_bytes=len(data),input_sha256=sha256(data).hexdigest(),
                slots=len(expected),sequential_sha256=sha256(expected.tobytes()).hexdigest(),
                reconstructed_sha256=variants)

manifest, output=map(Path,sys.argv[1:3])
rng=random.Random(4012)
cases=[
    ('collision_chain',b'\0'*(8*WINDOW+21)),
    ('random_partial_epoch',rng.randbytes(8*WINDOW+51)),
]
for row in json.loads(manifest.read_bytes()):
    source=Path(row['input'])
    if source.stat().st_size>=2*WINDOW:
        data=source.read_bytes()
        assert sha256(data).hexdigest()==row['input_sha256']
        cases.append((row['name'],data))
result=dict(record='Exact slot equality in the source recurrence model',cases={})
for name,data in cases:
    result['cases'][name]=check(data)
    print(name,len(data),result['cases'][name]['sequential_sha256'],flush=True)
output.write_text(json.dumps(result,indent=2)+'\n')
