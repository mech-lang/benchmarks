"""Compare bounded greedy matches that can reclaim pending literals."""

from itertools import product
from pathlib import Path
import json
import runpy


def extend(rows, data, limit):
    result = []
    for start, choices in enumerate(rows):
        translated = []
        for width,distance in choices:
            before = min(limit, 258-width, start-distance)
            back = 0
            while back < before and data[start-1-back] == data[start-distance-1-back]:
                back += 1
            translated.append((width,distance,back))
        result.append(translated)
    return result


def choose(rows, depth, policy, literal, match, penalty, minimum, support):
    output = []
    end = len(rows)
    probes = 0
    pos = covered = 0
    length_slot = support['length_slot']
    distance_slot = support['distance_slot']
    length_extra = support['LENGTH_EXTRA']

    def evaluate(index, anchor, available):
        chosen = None
        for width,distance,back in rows[index]:
            if width<minimum:
                continue
            used_back = min(back, index-available)
            ranked_back = used_back if policy=='price' else 0
            size = width + ranked_back
            front = index - used_back
            slots = distance_slot[distance]
            score = (literal*size - match - length_extra[length_slot[size]] - max(0,slots//2-1)
                     - max(0,index-ranked_back-anchor)*penalty)
            if score>0:
                option = (score,-front,width+used_back,-distance,index+width)
                if chosen is None or option>chosen:
                    chosen=option
        return chosen

    while pos < end-2:
        probes += 1
        selected = evaluate(pos,pos,covered)
        if selected is None:
            pos += 1
            continue
        for delta in range(1,min(depth,end-pos)):
            probes += 1
            test = evaluate(pos+delta,pos,covered)
            if test is not None and test[0]>selected[0]:
                selected = test
        _,start,length,distance,pos = selected
        output.append((-start,length,-distance))
        covered = pos
    return output,probes


def main():
    support=runpy.run_path('quality-round/diagnostic/short-encoding-cost.py')
    matches=runpy.run_path('quality-round/diagnostic/medium-key-mix.py')['matches']
    inventory=Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/evidence/route-memory-tools/fixture-preparation/fixtures.json')
    stages=Path('quality-round/diagnostic')
    ordinary=json.loads((stages/'medium-key-mix.json').read_bytes())
    out={}
    for row in json.loads(inventory.read_bytes()):
        case=row['name']
        if case not in ordinary:
            continue
        data=Path(row['input']).read_bytes()
        measured=ordinary[case]['reference_bytes']
        trials=[]
        specs=((3,5,8),(3,6,8),(3,5,7),(4,5,8),(3,6),(4,8))
        for widths,bits in product(specs,(12,14)):
            rows=matches(data,widths,bits)
            for cap in (2,6):
                adjusted=extend(rows,data,cap)
                for depth,policy,literal,match,penalty,least in product(
                        (2,3),('winner','price'),(4,5,6),(7,9,11),(2,4),(3,)):
                    tokens,calls=choose(adjusted,depth,policy,literal,match,penalty,least,support)
                    header,payload=support['encode_cost'](data,tokens)
                    size=(header+payload+7)//8
                    trials.append({'keys':widths,'bits':bits,'cap':cap,'depth':depth,'policy':policy,
                                   'literal':literal,'match':match,'penalty':penalty,'minimum':least,
                                   'bytes':size,'probes':calls,'matches':len(tokens)})
        trials.sort(key=lambda v:(v['bytes'],v['probes']))
        out[case]={'reference_bytes':measured,'trials':trials}
        print(case,measured,'passing',sum(v['bytes']<=measured for v in trials),'best',trials[:2],flush=True)
    (stages/'medium-backward-extend.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
