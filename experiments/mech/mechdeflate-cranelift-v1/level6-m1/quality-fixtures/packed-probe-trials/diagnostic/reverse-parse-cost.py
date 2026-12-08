"""Price compact backward planning with at most one stored choice per source byte."""

from collections import Counter
from itertools import product
from pathlib import Path
import json
import runpy


MASK64=(1<<64)-1
MIX=11400714819323198485
SPECS=(((4,1),(8,1)),((3,1),(6,1)),((3,1),(5,1),(8,1)),((4,1),(5,1),(8,1)),((3,1),(5,2),(8,1)))
POLICIES=((4,7,0),(5,7,0),(5,9,0),(6,9,0),(4,7,1),(5,7,1),(5,9,1),(5,9,2),(6,9,2),
          ('sample',7,0),('sample',9,0),('sample',7,1),('sample',9,1),('sample',9,2))


def edges(data,specification,bits):
    n=len(data)
    heads=[{} for _ in specification]
    out=[()] * n
    work=0
    for at in range(n-2):
        maximum=min(258,n-at)
        record={}
        for (width,count),head in zip(specification,heads):
            if maximum<width:
                continue
            key=int.from_bytes(data[at:at+width],'little')
            hashcode=((key*MIX)&MASK64)>>(64-bits)
            recent=head.get(hashcode,())
            head[hashcode]=(at,*recent[:count-1])
            for prior in recent:
                distance=at-prior
                if distance>32767 or distance in record:
                    continue
                span=0
                while span<maximum and data[at+span]==data[prior+span]:
                    span+=1
                record[distance]=span
                work += 1
        out[at]=tuple((span,distance) for distance,span in record.items() if span>=3)
    return out,work


def plan(rows, prefix, overhead, trim, extra_lengths, extra_offsets):
    count=len(rows)
    score=[0]*(count+1)
    path=[None]*count
    count_edges=0
    for at in range(count-3,-1,-1):
        best=score[at+1]
        for length,dist in rows[at]:
            d=overhead+extra_offsets[dist]
            for chosen in range(length,max(2,length-trim-1),-1):
                end=at+chosen
                gain=prefix[end]-prefix[at]-d-extra_lengths[chosen]
                rank=score[end]+gain
                count_edges+=1
                if rank>best:
                    best=rank
                    path[at]=(chosen,dist)
        score[at]=best
    tokens=[]
    at=0
    while at<count:
        step=path[at]
        if step is None:
            at+=1
        else:
            length,dist=step
            tokens.append((at,length,dist))
            at+=length
    return tokens,count_edges


def payload(data,tokens,limit,encode):
    start=0
    end=len(data)
    pending=[]
    stop=min(limit,end)
    coded=0
    for at,width,distance in tokens:
        if at>=stop:
            coded+=sum(encode(data[start:stop],pending))
            pending=[]
            start=stop
            stop=min(stop+limit,end)
            while at>=stop and stop<end:
                coded+=sum(encode(data[start:stop],[]))
                start=stop
                stop=min(stop+limit,end)
        if at+width>stop:
            stop=at+width
        pending.append((at-start,width,distance))
    while stop<end:
        coded+=sum(encode(data[start:stop],pending))
        pending=[]
        start=stop
        stop=min(stop+limit,end)
    if start<stop:
        coded+=sum(encode(data[start:stop],pending))
    return (coded+7)//8


def evaluate(data,sizes,keys,bits,policies,huffman):
    huffman_cost=huffman['encode_cost']
    lengths=[huffman['LENGTH_EXTRA'][huffman['length_slot'][i]] for i in range(259)]
    distances=[max(0,huffman['distance_slot'][i]//2-1) for i in range(32769)]
    prepared,visits=edges(data,keys,bits)
    sample=huffman['widths'](Counter(data[:4096]),14)
    prefix={}
    for model in {p[0] for p in policies}:
        v=[0]
        for byte in data:
            cost=min(8,max(3,sample.get(byte,8))) if model=='sample' else model
            v.append(v[-1]+cost)
        prefix[model]=v
    for literal,overhead,trim in policies:
        tokens,checks=plan(prepared,prefix[literal],overhead,trim,lengths,distances)
        scores={str(block):payload(data,tokens,block,huffman_cost) for block in sizes}
        yield {'keys':keys,'hash_bits':bits,'literal':literal,'overhead':overhead,'trim':trim,
               'sizes':scores,'matches':len(tokens),'checked_positions':visits,'checked_edges':checks}


def main():
    diag=Path('quality-round/diagnostic')
    huffman=runpy.run_path(str(diag/'short-encoding-cost.py'))
    inventory=Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/evidence/route-memory-tools/fixture-preparation/fixtures.json')
    reference=json.loads(Path('quality-round/medium-local-codebook/full/verified.json').read_bytes())
    fixtures=json.loads(inventory.read_bytes())
    wanted=('prefix-natural-4096','prefix-natural-8192','prefix-natural-16384','prefix-natural-32768',
            'heldout-slides-65537','prefix-natural-65536')
    output={}
    for case in fixtures:
        name=case['name']
        if name not in wanted:
            continue
        data=Path(case['input']).read_bytes()
        size=reference[name]['libdeflate']['bytes']
        simulation=[]
        for keys,bits in product(SPECS,(12,15)):
            simulation.extend(evaluate(data,(32768,65536),keys,bits,POLICIES,huffman))
        simulation.sort(key=lambda a:(min(a['sizes'].values()),a['checked_edges']))
        passed=sum(min(r['sizes'].values())<size for r in simulation)
        simpler=[a for a in simulation if len(a['keys'])==2 and a['trim']==0]
        print(name,size,'size passes',passed,'best',simulation[0],'best two positions',simpler[0],flush=True)
        output[name]={'reference_bytes':size,'trials':simulation}
    with (diag/'reverse-parse-cost.json').open('w') as save:
        json.dump(output,save,indent=2)
        save.write('\n')


if __name__=='__main__':
    main()
