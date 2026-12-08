"""Estimate exact DEFLATE costs for one-pass bounded key probes."""

from collections import Counter
from itertools import product
from pathlib import Path
from subprocess import check_output
import json
import runpy


MOD = (1<<64)-1
SPECS = ((3,5), (3,6), (3,7), (3,8), (4,5), (4,6), (4,7), (4,8), (4,10),
         (3,5,7), (3,5,8), (3,6,8), (4,5,8), (4,6,8), (4,6,9), (4,6,8,12))


def matches(data, widths, bits):
    n = len(data)
    heads = [[-1] * (1<<bits) for _ in widths]
    keys = [(1<<(8*width))-1 for width in widths]
    rows = [()] * n
    for at in range(n-2):
        maximum = min(258,n-at)
        word = int.from_bytes(data[at:at+max(widths)],'little')
        checked = set()
        row = []
        for table,mask,width in zip(heads,keys,widths):
            if maximum < width:
                continue
            index = (((word&mask)*11400714819323198485)&MOD) >> (64-bits)
            before = table[index]
            table[index] = at
            distance = at-before
            if before<0 or distance>32767 or before in checked:
                continue
            checked.add(before)
            limit = 0
            while limit<maximum and data[at+limit] == data[before+limit]:
                limit+=1
            if limit>=3:
                row.append((limit,distance))
        rows[at] = tuple(row)
    return rows


def choose(rows, alphabet, depth, eager, penalty):
    result = []
    pos = 0
    probes = 0
    while pos < len(rows)-2:
        probes += 1
        best = rows[pos]
        if best is None:
            pos += 1
            continue
        score, length, distance = best
        at = pos
        if length < eager:
            for delta in range(1,min(depth,len(rows)-pos)):
                probes += 1
                following = rows[pos+delta]
                if following:
                    gain, candidate_width, candidate_offset = following
                    gain -= delta*penalty
                    if gain > score:
                        score, length, distance = gain, candidate_width, candidate_offset
                        at = pos+delta
        result.append((at,length,distance))
        pos = at+length
    return result, probes


def formula(path, data, support, lib_bytes):
    encode = support['encode_cost']
    distance_slot = support['distance_slot']
    length_slot = support['length_slot']
    extra = support['LENGTH_EXTRA']
    result = []
    for widths,bits in product(SPECS, (12,14)):
        rows = matches(data,widths,bits)
        for alphabet,minimum_cost,limit in product((4,5,6), (7,9,11), (3,4)):
            def prices(options):
                valid = []
                for length,distance in options:
                    score = (alphabet*length - minimum_cost - extra[length_slot[length]]
                             - max(0,distance_slot[distance]//2-1))
                    if length>=limit and score>0:
                        valid.append((score,length,-distance))
                if not valid:
                    return None
                score,length,offset = max(valid)
                return score,length,-offset
            ranked = [prices(row) for row in rows]
            for depth,eager,penalty in ((1,0,0),(2,8,2),(2,12,2),(2,259,2),
                                       (2,259,4),(3,8,2),(3,12,2),(3,259,2),(3,259,4)):
                tokens,probes = choose(ranked,alphabet,depth,eager,penalty)
                header,payload = encode(data,tokens)
                size = (header+payload+7)//8
                result.append({'keys':widths,'bits':bits,'literal':alphabet,'match':minimum_cost,
                               'minimum':limit,'depth':depth,'eager':eager,'penalty':penalty,
                               'bytes':size,'probes':probes,'matches':len(tokens),
                               'ratio':size/lib_bytes})
    return sorted(result,key=lambda v:(v['bytes'],v['probes']))


def main():
    support=runpy.run_path('quality-round/diagnostic/short-encoding-cost.py')
    inventory=Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/evidence/route-memory-tools/fixture-preparation/fixtures.json')
    names=('prefix-natural-4096','prefix-natural-8192','prefix-natural-16384','heldout-window-32768')
    trials={}
    for row in json.loads(inventory.read_bytes()):
        case=row['name']
        if case not in names:
            continue
        data=Path(row['input']).read_bytes()
        stream=check_output(['./libdeflate',row['input'],row['prefix'],str(row['capacity']),'--verify'])[row['prefix_bytes']:]
        decoded=support['blocks'](stream,data)
        if len(decoded)!=1 or decoded[0]['kind']!=2:
            continue
        assert (sum(support['encode_cost'](data,decoded[0]['tokens']))+7)//8==len(stream)
        tested=formula(case,data,support,len(stream))
        trials[case]={'reference_bytes':len(stream),'trials':tested}
        print(case,len(stream),'passing',sum(v['ratio']<=1.0 for v in tested),'best',tested[:3],flush=True)
    out=Path('quality-round/diagnostic/medium-key-mix.json')
    out.write_text(json.dumps(trials,indent=2)+'\n')


if __name__=='__main__':
    main()
