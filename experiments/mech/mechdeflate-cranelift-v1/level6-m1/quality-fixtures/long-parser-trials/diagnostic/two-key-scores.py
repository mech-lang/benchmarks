"""Model the short two-key parser's actual hash tables and candidate scores."""

from itertools import product
from pathlib import Path
import json
import runpy
import subprocess
import sys

from deflate_blocks import blocks


def index(data, long_width):
    short = [None]*4096
    longer = [None]*4096
    options = [[] for _ in data]
    for at in range(len(data)-2):
        maximum = min(258,len(data)-at)
        window = int.from_bytes(data[at:at+8],'little')
        key = window & 0xffffff
        wide = window & ((1<<(8*long_width))-1)
        head = ((key*506832829)&0xffffffff)>>20
        long = ((wide*11400714819323198485)&0xffffffffffffffff)>>52
        previous = short[head]
        extended = longer[long] if maximum >= 8 else None
        short[head] = at
        longer[long] = at
        for match in dict.fromkeys((previous,extended)):
            if match is None:
                continue
            width = 0
            while width < maximum and data[at+width] == data[match+width]:
                width += 1
            if width >= 3:
                options[at].append((width,at-match))
    return options


def select(options, literal_cost, distance_weight, skip_cost, use_tie_cost, within, three_byte_distance=2048):
    chosen = []
    at = 0
    while at <= len(options)-3:
        choice = None
        for delta in range(3):
            entries = [entry for entry in options[at+delta] if entry[0] > 3 or entry[1] <= three_byte_distance]
            if entries and not within:
                entries = [max(entries,key=lambda pair:(pair[0],-pair[1]))]
            for width,distance in entries:
                score = width*literal_cost - delta*skip_cost - (distance.bit_length()-1)*distance_weight
                distance_tie = -distance if use_tie_cost else 0
                if score > 0:
                    trial = (score,distance_tie,-delta,width,-distance)
                    if choice is None or trial[:3] > choice[:3]:
                        choice = trial
        if choice is None:
            at += 3
            continue
        _,_,delta,width,distance = choice
        start = at-delta
        chosen.append((start,width,-distance))
        at = start+width
    return chosen


def main():
    inventory, fixture_name, worker, output = sys.argv[1:]
    fixture = next(row for row in json.loads(Path(inventory).read_bytes()) if row['name'] == fixture_name)
    data = Path(fixture['input']).read_bytes()
    stream = subprocess.check_output([worker,fixture['input'],fixture['prefix'],
                                      str(fixture['capacity']),'--verify'])[fixture['prefix_bytes']:]
    baseline = blocks(stream,data)
    assert len(baseline)==1
    baseline_tokens = [tuple(token) for token in baseline[0]['tokens']]
    helper = runpy.run_path(str(Path(__file__).with_name('parser-cost.py')))
    bits = helper['bits']
    assert select(index(data,6),1,0,1,False,False) == baseline_tokens
    result = []
    for width in (5,6,7,8):
        rows = index(data,width)
        for scale, penalty, skip, tie, within, three in product((4,8),range(4),(4,6,8,10),(False,True),(False,True),(0,16,32,64,128,256,512,2048)):
            tokens = select(rows,scale,penalty,skip,tie,within,three)
            result.append({'key_width':width,'literal_weight':scale,'distance_weight':penalty,'skip_weight':skip,
                           'nearer_wins_ties':tie,'weigh_both_heads':within,'data_bits':bits(data,tokens),
                           'three_byte_distance':three,'matches':len(tokens)})
    result.sort(key=lambda x:x['data_bits'])
    Path(output).write_text(json.dumps({'baseline_data_bits':bits(data,baseline_tokens),'trials':result},indent=2)+'\n')
    print('Modeled baseline matches actual two-key tokens. Data bits',bits(data,baseline_tokens))
    reported = set()
    for record in result:
        signature = tuple(record[name] for name in ('data_bits','key_width','literal_weight','distance_weight'))
        if signature not in reported:
            print(record)
            reported.add(signature)
            if len(reported)>=8:
                break


if __name__ == '__main__':
    main()
