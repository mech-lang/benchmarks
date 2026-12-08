"""Estimate complete Level 6 streams for alternative short-match decisions."""

from collections import Counter, deque
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import runpy
import subprocess
import sys

from deflate_blocks import LENGTH_EXTRA, blocks


DIAGNOSTIC = Path(__file__).resolve().parent
match_index = runpy.run_path(str(DIAGNOSTIC/'two-key-scores.py'))['index']
cost_support = runpy.run_path(str(DIAGNOSTIC/'parser-cost.py'))
histograms = cost_support['histograms']
length_slot = cost_support['LSLOTS']
distance_slot = cost_support['DSLOTS']
header_support = runpy.run_path(str(DIAGNOSTIC/'header-runs.py'))
run_policy = header_support['run_policy']
inspect_header = header_support['inspect_header']
PRECODE_ORDER = header_support['PRECODE_ORDER']


def widths(frequencies, maximum):
    sorted_symbols = sorted((count, symbol) for symbol,count in frequencies.items() if count)
    if len(sorted_symbols) < 2:
        chosen = sorted_symbols[0][1] if sorted_symbols else 0
        return {0:1, chosen if chosen else 1:1}
    leaves = deque((weight,index) for index,(weight,_) in enumerate(sorted_symbols))
    nodes = deque()
    children = []

    def take():
        if leaves and (not nodes or leaves[0][0] <= nodes[0][0]):
            return leaves.popleft()
        return nodes.popleft()

    while len(leaves)+len(nodes) > 1:
        left, right = take(), take()
        children.append((left[1],right[1]))
        nodes.append((left[0]+right[0],len(sorted_symbols)+len(children)-1))
    stack = [(nodes[0][1],0)]
    counts = Counter()
    while stack:
        node, depth = stack.pop()
        if node < len(sorted_symbols):
            counts[depth] += 1
            continue
        left,right = children[node-len(sorted_symbols)]
        stack.extend(((left,depth+1),(right,depth+1)))
    if max(counts) > maximum:
        result = Counter({1:2})
        nodes_left = [(nodes[0][1],0)]
        # The reference adjusts the available length counts while visiting
        # internal nodes in reverse construction order.
        depths = {nodes_left[0][0]:0}
        for child,depth in nodes_left:
            if child >= len(sorted_symbols):
                nodes_left.extend((n,depth+1) for n in children[child-len(sorted_symbols)])
                depths[child] = depth
        for index in reversed(range(len(children)-1)):
            depth = depths[len(sorted_symbols)+index]
            allowed = depth if depth < maximum else max(d for d,n in result.items() if d<maximum and n)
            result[allowed] -= 1
            result[allowed+1] += 2
        counts = result
    assigned = (d for d in sorted(counts,reverse=True) for _ in range(counts[d]))
    return {sym:d for (_,sym),d in zip(sorted_symbols,assigned,strict=True)}


def encode_cost(data, tokens):
    literal, distance, extra = histograms(data,tokens)
    lit_codes = widths(literal,14)
    dist_codes = widths(distance,15)
    plain = [lit_codes.get(i,0) for i in range(max(256,max(lit_codes))+1)]
    plain.extend(dist_codes.get(i,0) for i in range(max(dist_codes)+1))
    run_counts = Counter(run_policy(plain,11,3))
    pre_codes = widths(run_counts,7)
    explicit = max(4,max(1+PRECODE_ORDER.index(code) for code in pre_codes))
    extra_header = {16:2,17:3,18:7}
    header = 17 + 3*explicit + sum(n*(pre_codes[symbol]+extra_header.get(symbol,0))
                                   for symbol,n in run_counts.items())
    payload = extra + sum(n*lit_codes[sym] for sym,n in literal.items())
    payload += sum(n*dist_codes[sym] for sym,n in distance.items())
    return header,payload


def assigned_match_prices(width, distance, literal_widths, distance_widths):
    len_slot = length_slot[width]
    dst_slot = distance_slot[distance]
    return (literal_widths.get(257+len_slot,5)+LENGTH_EXTRA[len_slot]
            +distance_widths.get(dst_slot,5)+max(0,dst_slot//2-1))


def plausible_matches(options, slack):
    for maximum,distance in options:
        for width in range(max(3,maximum-slack),maximum+1):
            yield width,distance


def local_parse(options, prefix, prices, lookahead, penalty, on_miss, slack):
    chosen = []
    at = 0
    while at < len(options)-2:
        possible = []
        for delta in range(min(lookahead,len(options)-at)):
            start = at+delta
            for width,distance in plausible_matches(options[start],slack):
                gain = prefix[start+width] - prefix[start] - prices(width,distance)
                gain -= delta*penalty
                if gain > 0:
                    possible.append((gain,-delta,width,-distance))
            if delta==0 and not possible and on_miss=='advance':
                break
        if not possible:
            at += lookahead if on_miss=='window' else 1
            continue
        _,delta,width,distance = max(possible)
        start = at-delta
        chosen.append((start,width,-distance))
        at = start+width
    return chosen


def shortest_path(data, options, lits, dists, slack):
    n = len(data)
    cost = [0]*(n+1)
    choices = [None]*n
    for at in range(n-1,-1,-1):
        cost[at] = lits.get(data[at],10)+cost[at+1]
        for width,distance in plausible_matches(options[at],slack):
            proposed = assigned_match_prices(width,distance,lits,dists)+cost[at+width]
            if proposed < cost[at]:
                cost[at] = proposed
                choices[at] = (width,distance)
    result = []
    at = 0
    while at < n:
        choice = choices[at]
        if choice:
            width,distance = choice
            result.append((at,width,distance))
            at += width
        else:
            at += 1
    return result


def main():
    inventory,fixture_name,worker,output = sys.argv[1:]
    row = next(item for item in json.loads(Path(inventory).read_bytes()) if item['name']==fixture_name)
    data = Path(row['input']).read_bytes()
    stream = subprocess.check_output([worker,row['input'],row['prefix'],str(row['capacity']),'--verify'])[row['prefix_bytes']:]
    baseline = blocks(stream,data)[0]
    tokens = [tuple(token) for token in baseline['tokens']]
    base = (baseline['header_bits'],baseline['bits']-baseline['header_bits'])
    assert encode_cost(data,tokens)==base, (base,encode_cost(data,tokens),inspect_header(stream)[2])
    raw = widths(Counter(data),14)
    lit_counts,dist_counts,_ = histograms(data,tokens)
    previous_lit,previous_dist = widths(lit_counts,14),widths(dist_counts,15)
    results = []
    for key in (3,4,5,6,7,8):
        options = match_index(data,key)
        for slack in (0,1,2):
            result = shortest_path(data,options,previous_lit,previous_dist,slack)
            # A second cost estimate from the selected parse stays diagnostic.
            ref_lit,ref_dst,_ = histograms(data,result)
            second = shortest_path(data,options,widths(ref_lit,14),widths(ref_dst,15),slack)
            for round_number, plan in enumerate((result,second),start=1):
                header,payload = encode_cost(data,plan)
                results.append({'key':key,'slack':slack,'pass':round_number,
                                'mode':'shortest-path','header':header,'payload':payload,'matches':len(plan)})
        for depth,on_miss,penalty,price in product((2,3),('window','advance'),(0,2,4,6),('flat4','flat5','flat6','observed','prior')):
            prefix = [0]
            for byte in data:
                unit = raw.get(byte,10) if price=='observed' else (
                    previous_lit.get(byte,10) if price=='prior' else int(price[-1]))
                prefix.append(prefix[-1]+unit)
            def prices(width,distance):
                if price=='prior':
                    return assigned_match_prices(width,distance,previous_lit,previous_dist)
                return 8+LENGTH_EXTRA[length_slot[width]]+max(0,distance_slot[distance]//2-1)
            plan = local_parse(options,prefix,prices,depth,penalty,on_miss,0)
            header,payload = encode_cost(data,plan)
            results.append({'key':key,'depth':depth,'on_miss':on_miss,'penalty':penalty,'price':price,
                            'mode':'local','header':header,'payload':payload,'matches':len(plan)})
    for entry in results:
        entry['bytes'] = (entry['header']+entry['payload']+7)//8
    results.sort(key=lambda entry:(entry['bytes'],entry['header']+entry['payload']))
    evidence = {'fixture':fixture_name,'input_sha256':sha256(data).hexdigest(),
                'baseline':{'header':base[0],'payload':base[1],'bytes':len(stream)},'trials':results}
    Path(output).write_text(json.dumps(evidence,indent=2)+'\n')
    print('Exact stream model',evidence['baseline'])
    for mode in ('local','shortest-path'):
        matching = [entry for entry in results if entry['mode']==mode]
        print(mode,matching[:8])


if __name__ == '__main__':
    main()
