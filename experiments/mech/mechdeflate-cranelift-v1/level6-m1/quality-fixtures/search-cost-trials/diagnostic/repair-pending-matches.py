"""Estimate whether extending the next match can replace an earlier short edge."""

from itertools import product
from pathlib import Path
import json
import runpy


MODELS=Path('quality-round/diagnostic')
SPECS=(((4,1),(8,1)),((3,1),(6,1)),((4,2),(8,1)),((3,1),(5,2),(8,1)),((4,1),(5,1),(8,1)))
CASES=('prefix-natural-4096','prefix-natural-8192','prefix-natural-16384','prefix-natural-32768',
       'prefix-natural-65536','heldout-slides-65537')


def repair(data,tokens,cap,overlap,fixed,lit_price,model):
    output=[]
    changes=0
    removed=0
    probes=0
    length_slot=model['length_slot']
    distance_slot=model['distance_slot']
    length_extra=model['LENGTH_EXTRA']

    def gain(size,offset):
        return size*lit_price-fixed-length_extra[length_slot[size]]-max(0,distance_slot[offset]//2-1)

    for position,length,distance in tokens:
        current=(position,length,distance)
        if not output:
            output.append(current)
            continue
        prev_at,prev_length,prev_dist=output[-1]
        claim=output[-2][0]+output[-2][1] if len(output)>=2 else 0
        if position - (prev_at + prev_length) >= cap:
            output.append(current)
            continue
        earliest=max(claim,distance,position-cap,position+length-258)
        start=position
        while start>earliest and data[start-1]==data[start-distance-1]:
            start-=1
        probes+=1
        if start==position:
            output.append(current)
            continue
        original=gain(prev_length,prev_dist)+gain(length,distance)
        frame=position+length
        best=(original,-position,prev_length,length)
        reach=(start,max(start,prev_at+prev_length))
        for begin in reach:
            if begin>=position:
                continue
            left=max(0,min(prev_length,begin-prev_at))
            if not overlap and 0<left<prev_length:
                continue
            if left<3:
                left=0
            grown=frame-begin
            prev_cost=gain(left,prev_dist) if left else 0
            choice=prev_cost+gain(grown,distance),-begin,left,grown
            if choice>best:
                best=choice
        _,at,keep,complete=best
        if -at < position:
            changes+=1
            if keep==0:
                output.pop()
                removed+=1
            elif keep!=prev_length:
                output[-1]=(prev_at,keep,prev_dist)
            current=(-at,complete,distance)
        output.append(current)
    end=0
    for at,length,distance in output:
        assert end<=at and 3<=length<=258
        assert data[at:at+length]==data[at-distance:at-distance+length] and distance<=at
        end=at+length
    return output,{'changed':changes,'removed':removed,'extra_left_probes':probes}


def main():
    huffman=runpy.run_path(str(MODELS/'short-encoding-cost.py'))
    matches=runpy.run_path(str(MODELS/'medium-recent-heads.py'))['matches']
    greedy=runpy.run_path(str(MODELS/'medium-backward-extend.py'))
    payload=runpy.run_path(str(MODELS/'reverse-parse-cost.py'))['payload']
    inventory=Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/evidence/route-memory-tools/fixture-preparation/fixtures.json')
    base=json.loads(Path('quality-round/medium-tight/full/verified.json').read_bytes())
    reports={}
    for row in json.loads(inventory.read_bytes()):
        name=row['name']
        if name not in CASES:
            continue
        data=Path(row['input']).read_bytes()
        reference=base[name]['libdeflate']['bytes']
        trials=[]
        for keys,bits in product(SPECS,(14,16)):
            considered=matches(data,keys,bits)
            rows=greedy['extend'](considered,data,0)
            for depth,literal,fixed in ((1,5,7),(2,5,7),(2,6,9),(3,5,7),(3,6,9)):
                tokens,probed=greedy['choose'](rows,depth,'price',literal,fixed,2,3,huffman)
                original=payload(data,tokens,32768,huffman['encode_cost'])
                for cap,overlap in product((6,12,24),(False,True)):
                    amended,counts=repair(data,tokens,cap,overlap,fixed,literal,huffman)
                    written=payload(data,amended,32768,huffman['encode_cost'])
                    trials.append({'keys':keys,'bits':bits,'depth':depth,'literal_price':literal,
                                   'match_price':fixed,'cap':cap,'shorten_previous':overlap,
                                   'size_before':original,'size_after':written,'probed':probed,**counts})
        trials.sort(key=lambda r:(r['size_after'],r['probed']))
        passing=[r for r in trials if r['size_after']<reference]
        fastest=sorted(passing,key=lambda r:(len(r['keys']),r['probed'],r['size_after']))
        print(name,reference,'passing',len(passing),'smallest',trials[0],'least probing',fastest[:1],flush=True)
        reports[name]={'reference_bytes':reference,'trials':trials}
    for case,tag in (('prefix-natural-4096','fast'),('prefix-natural-1048576','selected')):
        inventory_row=next(item for item in json.loads(inventory.read_bytes()) if item['name']==case)
        data=Path(inventory_row['input']).read_bytes()
        measured=json.loads((MODELS/f'{case}-{tag}-blocks.json').read_bytes())
        tokens=[tuple(t) for block in measured for t in block['tokens']]
        original=payload(data,tokens,131072,huffman['encode_cost'])
        report=[]
        for cap,overlap in product((6,12,24),(False,True)):
            rearranged,counts=repair(data,tokens,cap,overlap,9,5,huffman)
            written=payload(data,rearranged,131072,huffman['encode_cost'])
            report.append({'cap':cap,'shorten_previous':overlap,'after':written,**counts})
        reports[f'{case}-fast-stream']={'reference_bytes':base[case]['libdeflate']['bytes'],'before':original,'trials':report}
        print(case,'prior speed parser',original,'best repaired',min(r['after'] for r in report),flush=True)
    (MODELS/'repair-pending-matches.json').write_text(json.dumps(reports,indent=2)+'\n')


if __name__=='__main__':
    main()
