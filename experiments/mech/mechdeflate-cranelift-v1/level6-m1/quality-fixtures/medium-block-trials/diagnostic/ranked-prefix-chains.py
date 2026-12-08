"""Count exactly skippable predecessors using a longer key and original rank."""

from collections import Counter
from itertools import product
from pathlib import Path
import json
import runpy


def run_index(data, width, capacity, follow_group, parse, original):
    # The candidate queue is the exact original four-byte hash chain.
    # Its cardinality retains the attempt budget across each longer-key jump.
    table = {}
    by_prefix = {}
    tags = {}
    short_ranks = {}
    previous = {}
    tracked = Counter()
    end = len(data)

    def original_bucket(position):
        word = int.from_bytes(data[position:position+4], 'little')
        return ((word*506832829) & 4294967295) >> 16 if position else 0

    def longer_key(position):
        return int.from_bytes(data[position:position+width], 'little')

    def slot(key):
        return ((key*11400714819323198485) & 18446744073709551615) >> (64-(capacity.bit_length()-1))

    def index(position, key4):
        short_head = table.get(key4,-1)
        short_ranks[position] = short_ranks.get(short_head,0)+1
        previous[position] = short_head
        table[key4] = position
        first_key = int.from_bytes(data[:4], 'little') if not position else 0
        hashed_first = ((first_key * 506832829) & 4294967295) >> 16
        if end-position >= width and (position or not hashed_first):
            key = longer_key(position)
            hashed = slot(key)
            old_key = tags.setdefault(hashed,key)
            tracked['long_updates'] += 1
            if old_key != key:
                tags[hashed] = -1
            if tags[hashed] != -1:
                prior = by_prefix.get(hashed,-1)
                by_prefix[hashed] = position
                previous[('long',position)] = prior
        return short_head

    def probe(position, floor, budget):
        available = end-position
        if available<5:
            return floor,0
        maximum = min(available,258)
        nice = min(maximum,65)
        key4 = original_bucket(position)
        key = longer_key(position) if available>=width and position else -1
        hashed = slot(key) if key>=0 else -1
        old_tag = tags.get(hashed)
        target = by_prefix.get(hashed,-1) if old_tag==key else -1
        eligible = key>=0 and (old_tag is None or old_tag != -1)
        cursor = index(position,key4)
        best = floor
        distance = 0
        jumped = False
        while cursor>=0 and budget and best<nice:
            if best>=width-1 and eligible and (not jumped or follow_group):
                while target>=0 and short_ranks[target]>short_ranks[cursor]:
                    target=previous[('long',target)]
                    tracked['alignment_visits'] += 1
                if target<0:
                    tracked['empty_exact_groups'] += 1
                    break
                skipped=short_ranks[cursor]-short_ranks[target]
                tracked['skips'] += min(budget,skipped)
                budget-=skipped
                if budget<=0:
                    break
                cursor=target
                target=previous[('long',target)]
                jumped=True
            same = data[position:position+4]==data[cursor:cursor+4]
            tracked['walks'] += 1
            if same:
                length=4
                while length<maximum and data[position+length]==data[cursor+length]:
                    length+=1
                if length>best:
                    best,distance=length,position-cursor
            cursor=previous[cursor]
            budget-=1
        return best,distance

    tokens = []
    minimum = parse['initial_floor'](data)
    position = 0
    while end-position>=5:
        length,distance=probe(position,minimum-1,35)
        if not distance:
            position+=1
            continue
        while length<min(end-position,65):
            floor = length if distance<=4 and length!=4 else length-1
            other, prior = probe(position+1,floor,17)
            if not prior or other<length or 4*(other-length)+distance.bit_length()<=prior.bit_length()+2:
                break
            position+=1
            length,distance=other,prior
        looked = length<min(end-position,65)
        tokens.append([position,length,distance])
        stop = position+length
        if end-stop>=5:
            for at in range(position+1+int(looked),stop):
                index(at,original_bucket(at))
        position=stop
    assert tokens==original, (width,capacity,follow_group,len(data))
    return dict(tracked)


def main():
    core = runpy.run_path('quality-round/diagnostic/medium-reference-cost.py')
    inventory = Path('/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/evidence/route-memory-tools/fixture-preparation/fixtures.json')
    cases = [row for row in json.loads(inventory.read_bytes()) if row['name'] in ('prefix-natural-4096','prefix-natural-8192')]
    results = []
    baseline = {}
    for case in cases:
        data = Path(case['input']).read_bytes()
        tokens, counts = core['parse'](data, True)
        baseline[case['name']] = counts
        for width,slots,follow in product((5,6,7,8),(4096,8192,16384), (False,True)):
            counts = run_index(data,width,slots,follow,core,tokens)
            results.append({'fixture':case['name'],'key_width':width,'slots':slots,'follow':follow,**counts})
    print(json.dumps({'reference':baseline,'trials':results}, indent=2))


if __name__ == '__main__':
    main()
