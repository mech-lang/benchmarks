"""Check how many predecessor visits can be traded for different match choices."""

from itertools import product
from pathlib import Path
import json
import runpy


def chains(data, limit=35):
    end=len(data)
    head={}
    predecessors=[-1]*end
    rows=[()]*end
    for position in range(end-4):
        key=int.from_bytes(data[position:position+4],'little')
        hashcode=((key*506832829) & 0xffffffff)>>16 if position else 0
        prior=head.get(hashcode,-1)
        head[hashcode]=position
        predecessors[position]=prior
        limit_length=min(258,end-position)
        found=[]
        for _ in range(limit):
            if prior<0:
                break
            width=0
            if data[prior:prior+4]==data[position:position+4]:
                width=4
                while width<limit_length and data[prior+width]==data[position+width]:
                    width+=1
            found.append((width,position-prior))
            prior=predecessors[prior]
        rows[position]=tuple(found)
    return rows


def parse(rows, minimum, budget, lazy_budget, nice, lazy_ceiling, method, extras):
    visits=queries=0
    n=len(rows)
    tokens=[]

    def match(position,floor,attempts):
        nonlocal visits,queries
        queries+=1
        goal=min(n-position,nice)
        length,distance=floor,0
        if length>=goal:
            return length,distance
        for width,offset in rows[position][:attempts]:
            visits+=1
            if width>length:
                length,distance=width,offset
                if length>=goal:
                    break
        return length,distance

    def price(length,distance):
        return method[0]*length-extras[0][length]-extras[1][distance]

    position=0
    while position<n-4:
        length,distance=match(position,minimum-1,budget)
        if not distance:
            position+=1
            continue
        while length<min(n-position,lazy_ceiling) and position+1<n-4:
            if method:
                floor=max(minimum-1,length-2)
            else:
                floor=length if distance<=4 and length!=4 else length-1
            candidate,offset=match(position+1,floor,lazy_budget)
            if not offset:
                break
            if method:
                prefer=price(candidate,offset)>price(length,distance)+method[1]
            else:
                prefer=candidate>=length and 4*(candidate-length)+distance.bit_length()>offset.bit_length()+2
            if not prefer:
                break
            position+=1
            length,distance=candidate,offset
        tokens.append((position,length,distance))
        position+=length
    return tokens,(queries,visits)


def main():
    root=Path('quality-round/diagnostic')
    baseline=runpy.run_path(str(root/'medium-reference-cost.py'))
    huffman=runpy.run_path(str(root/'short-encoding-cost.py'))
    extra_lengths=[huffman['LENGTH_EXTRA'][huffman['length_slot'][i]] for i in range(259)]
    extra_offsets=[max(0,huffman['distance_slot'][i]//2-1) for i in range(32769)]
    extras=extra_lengths,extra_offsets
    cases=Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/evidence/route-memory-tools/fixture-preparation/fixtures.json')
    output={}
    for row in json.loads(cases.read_bytes()):
        name=row['name']
        if name not in ('prefix-natural-4096','prefix-natural-8192'):
            continue
        data=Path(row['input']).read_bytes()
        model=chains(data)
        floor=baseline['initial_floor'](data)
        exact,counts=parse(model,floor,35,17,65,65,(),extras)
        prior,track=baseline['parse'](data,True)
        assert exact==list(map(tuple,prior)) and counts[1]==track['predecessors']
        reference=(sum(huffman['encode_cost'](data,exact))+7)//8
        trials=[]
        for (first,second),nice,lazy,method in product(
                ((4,4),(8,4),(8,8),(12,8),(12,12),(18,8),(18,12),(24,12),(35,17)),
                (8,12,16,20,32,65),(8,12,16,24,65),((),(4,2),(5,2),(5,4),(6,2))):
            if nice>16 and lazy<16 and second>12:
                continue
            tokens,(queries,visits)=parse(model,floor,first,second,nice,lazy,method,extras)
            size=(sum(huffman['encode_cost'](data,tokens))+7)//8
            trials.append({'initial_budget':first,'lazy_budget':second,'nice':nice,
                           'lazy_ceiling':lazy,'defer_price':method,'queries':queries,'visits':visits,
                           'bytes':size,'matches':len(tokens),'same_tokens':tokens==exact})
        trials.sort(key=lambda r:(r['visits'],r['bytes']))
        passing=[r for r in trials if r['bytes']<reference or r['same_tokens']]
        print(name,reference,counts, 'size passes',len(passing),'least visits',passing[:3],flush=True)
        output[name]={'reference_bytes':reference,'reference_visits':counts[1],'trials':trials}
    (root/'medium-bounded-lazy.json').write_text(json.dumps(output,indent=2)+'\n')


if __name__=='__main__':
    main()
