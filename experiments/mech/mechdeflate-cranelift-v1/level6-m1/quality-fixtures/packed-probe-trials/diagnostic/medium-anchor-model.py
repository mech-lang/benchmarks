"""Price parsers that search only at content-selected match positions."""

from itertools import product
from pathlib import Path
import json
import runpy
from subprocess import check_output


MASK64 = (1 << 64) - 1
HASH = 11400714819323198485
SPACE = frozenset(b' \t\n\r')


def selected(data, mode):
    if mode == 'dense':
        return list(range(len(data)))
    if mode == 'space':
        return [i for i,ch in enumerate(data) if ch in SPACE]
    if mode == 'boundary':
        return [i for i,ch in enumerate(data) if ch in SPACE or i==0 or data[i-1] in SPACE]
    if mode == 'separator':
        return [i for i,ch in enumerate(data) if not (65<=ch<=90 or 97<=ch<=122) or i==0
                or not (65<=data[i-1]<=90 or 97<=data[i-1]<=122)]
    mask = 1 if mode=='hash-half' else 3
    return [i for i in range(len(data)) if
            (int.from_bytes(data[i:i+4],'little') * HASH & MASK64) >> 46 & mask == 0]


def prepare(data, sites, mode, keys, sides):
    end=len(data)
    anchors=set(sites)
    head=[{} for _ in keys]
    rows={}
    insertions=0
    for i in range(end-3):
        watch=i in anchors
        if not watch and mode=='anchors':
            continue
        record={}
        for (width, count, total_bits), table in zip(keys,head):
            if end-i<width:
                continue
            key = int.from_bytes(data[i:i+width],'little')
            bucket = ((key*HASH)&MASK64) >> (64-total_bits)
            prior = table.get(bucket,())
            table[bucket]=(i,*prior[:count-1])
            insertions+=1
            if not watch:
                continue
            for j in prior:
                distance=i-j
                if distance>32767 or distance in record:
                    continue
                length=0
                while i+length < end and length <258 and data[i+length] == data[j+length]:
                    length+=1
                if length<3:
                    continue
                max_extra=min(i,j,sides,258-length)
                backward=0
                while backward<max_extra and data[i-backward-1]==data[j-backward-1]:
                    backward+=1
                record[distance]=(length,backward)
        if watch:
            rows[i]=tuple((length,distance,backward) for distance,(length,backward) in record.items())
    return rows, insertions


def plan(data, rows, sites, literal, costs, step, min_len, score_floor):
    end=len(data)
    tokens=[]
    checked=0
    prev_end=0
    q=0

    def choose(start, covered, first):
        opt = (0,0,0,0)
        visited=0
        for width,distance,backward in rows.get(start,()):
            if width<min_len:
                continue
            visited+=1
            recover=min(backward,start-covered)
            length=width+recover
            anchor=start-recover
            charge=max(0, anchor-first)*2
            unit=literal*length - score_floor - costs[0][length] - costs[1][distance] - charge
            if unit>0:
                opt=max(opt,(unit,-anchor,length,-distance))
        return opt, visited

    while q < len(sites) and prev_end < end:
        first=sites[q]
        q+=1
        if first<prev_end:
            continue
        selected, count = choose(first,prev_end,first)
        checked+=count
        if selected[0]==0:
            continue
        for test in sites[q:q+2]:
            if test-first>step:
                break
            other, count = choose(test,prev_end,first)
            checked+=count
            if other[0]>selected[0]:
                selected=other
        _,start,length,distance=selected
        start=-start
        tokens.append((start,length,-distance))
        prev_end=start+length
    return tokens,checked


def main():
    models=Path('quality-round/diagnostic')
    fits=runpy.run_path(str(models/'short-encoding-cost.py'))
    length_cost=[fits['LENGTH_EXTRA'][fits['length_slot'][i]] for i in range(259)]
    distance_cost=[max(0,fits['distance_slot'][i]//2-1) for i in range(32769)]
    inventory=Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/evidence/route-memory-tools/fixture-preparation/fixtures.json')
    output={}
    wanted=('prefix-natural-4096','prefix-natural-8192')
    capac=( ((3,1,12),(5,3,14),(8,1,12)), ((3,1,14),(5,3,14),(8,1,14)),
            ((4,3,12),(8,1,12)), ((4,8,12),(8,1,12)), ((4,3,14),(8,1,14)),
            ((4,2,12),(8,1,12)), ((4,2,12),(6,1,12)) )
    for case in json.loads(inventory.read_bytes()):
        name=case['name']
        if name not in wanted:
            continue
        data=Path(case['input']).read_bytes()
        native=check_output(['./libdeflate',case['input'],case['prefix'],str(case['capacity']),
                            '--verify'])[case['prefix_bytes']:]
        actual=fits['blocks'](native,data)
        assert len(actual)==1 and actual[0]['kind']==2
        trials=[]
        for kind in ('dense','space','boundary','separator','hash-half','hash-quarter'):
            sites=selected(data,kind)
            for retained,keys,back in product(('anchors','dense'),capac,(2,6,10)):
                if kind=='dense' and retained=='anchors':
                    continue
                rows,insertions=prepare(data,sites,retained,keys,back)
                for move,unit,floor,minimum in ((0,5,7,4),(3,5,7,4),(4,5,7,4),
                                                 (6,5,7,4),(4,6,7,3),(4,6,9,3),(6,6,7,3)):
                    tokens,visits=plan(data,rows,sites,unit,(length_cost,distance_cost),move,minimum,floor)
                    header,payload=fits['encode_cost'](data,tokens)
                    size=(header+payload+7)//8
                    trials.append({'anchor':kind,'insert':retained,'keys':keys,'reclaim':back,'lookahead':move,
                                   'literal_price':unit,'match_floor':floor,'minimum':minimum,'indexed':insertions,
                                   'sites':len(sites),'visits':visits,'bytes':size,'matches':len(tokens)})
        trials.sort(key=lambda r:(r['bytes'],r['indexed']+r['visits']))
        for label in ('dense','space','boundary','separator','hash-half','hash-quarter'):
            best=next(row for row in trials if row['anchor']==label)
            passes=sum(r['bytes']<len(native) for r in trials if r['anchor']==label)
            print(name,len(native),label,passes,best,flush=True)
        output[name]={'reference_bytes':len(native),'trials':trials}
    (models/'medium-anchor-model.json').write_text(json.dumps(output,indent=2)+'\n')


if __name__=='__main__':
    main()
