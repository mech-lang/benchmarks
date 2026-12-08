"""Check whether a second recent position can close the medium size gap."""

from itertools import product
from pathlib import Path
import json
import runpy


SPECS = (((3,1),(5,2),(8,1)), ((3,2),(5,1),(8,1)), ((3,1),(5,1),(8,2)),
         ((3,1),(4,2),(8,1)), ((4,2),(5,1),(8,1)), ((4,2),(6,1),(8,1)),
         ((3,1),(5,3),(8,1)), ((4,3),(8,1)), ((3,2),(6,2),(8,1)), ((4,3),(5,1),(8,1)),
         ((3,2),(5,2),(8,1)), ((4,4),(8,1)), ((4,8),(8,1)))


def matches(data,specification,bits):
    n=len(data)
    rows = [()] * n
    dictionaries = [dict() for _ in specification]
    for at in range(n-2):
        checked=set()
        row=[]
        maximum=min(258,n-at)
        for (width,count),table in zip(specification,dictionaries):
            if maximum<width:
                continue
            key=int.from_bytes(data[at:at+width],'little')
            cell=(key*11400714819323198485 & 18446744073709551615) >> (64-bits)
            recent=table.get(cell,())
            table[cell]=(at,*recent[:count-1])
            for before in recent:
                distance=at-before
                if distance>32767 or before in checked:
                    continue
                checked.add(before)
                length=0
                while length<maximum and data[at+length]==data[before+length]:
                    length+=1
                if length>=3:
                    row.append((length,distance))
        rows[at]=tuple(row)
    return rows


def main():
    stages=Path('quality-round/diagnostic')
    helper=runpy.run_path(str(stages/'medium-backward-extend.py'))
    reference=runpy.run_path(str(stages/'short-encoding-cost.py'))
    inventory=Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/evidence/route-memory-tools/fixture-preparation/fixtures.json')
    ordinary=json.loads((stages/'medium-key-mix.json').read_bytes())
    result={}
    for item in json.loads(inventory.read_bytes()):
        case=item['name']
        if case not in ordinary:
            continue
        data=Path(item['input']).read_bytes()
        reference_bytes=ordinary[case]['reference_bytes']
        trials=[]
        for spec,bits in product(SPECS,(12,14)):
            rows=matches(data,spec,bits)
            for cap in (0,2):
                adjusted=helper['extend'](rows,data,cap)
                for depth,literal,match,penalty,minimum in product((2,3),(4,5,6),(7,9,11),(2,4),(3,4)):
                    tokens,calls=helper['choose'](adjusted,depth,'price',literal,match,penalty,minimum,reference)
                    header,payload=reference['encode_cost'](data,tokens)
                    size=(header+payload+7)//8
                    trials.append({'keys':spec,'bits':bits,'cap':cap,'depth':depth,
                                   'literal':literal,'match':match,'penalty':penalty,'minimum':minimum,
                                   'bytes':size,'probes':calls,'matches':len(tokens)})
        trials.sort(key=lambda r:(r['bytes'],r['probes']))
        result[case]={'reference_bytes':reference_bytes,'trials':trials}
        print(case,reference_bytes,'strictly smaller',sum(r['bytes']<reference_bytes for r in trials),'best',trials[:2],flush=True)
    (stages/'medium-recent-heads.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
