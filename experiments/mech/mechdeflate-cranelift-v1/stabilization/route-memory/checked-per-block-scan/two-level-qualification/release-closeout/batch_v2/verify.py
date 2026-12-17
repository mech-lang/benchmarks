"""Reconstruct every scored block from raw ticks and the independently pinned schedule."""
import gzip
import itertools
from statistics import median

from support import read, require, same, sha, tree_hash
from .protocol import TIMEBASE, VERSION, decode, layout, case_spec


def replay(folder, spec, actors, index, balanced):
    same(tree_hash(read(folder/'spec.json')),tree_hash(spec),'case identity')
    same({p.name for p in folder.iterdir()},{a+'.stderr' for a in actors} |
         {'spec.json','raw.tsv.gz','warmups.json'},'case inventory')
    with gzip.open(folder/'raw.tsv.gz','rt',newline='') as stream:
        def reply(actor):
            slot, line = stream.readline().split('\t')
            same(slot,actor,'unexpected worker slot')
            require(line.endswith('\n'),'truncated record')
            return line[:-1]

        for actor in actors:
            expected = spec['workers'][actor]['role']
            same(reply(actor),'ready batch-v2 '+expected+' %d %d'%TIMEBASE,'clock or role')
            same((folder/(actor+'.stderr')).read_bytes(),b'','worker diagnostic')
        warm = {}
        for actor in (actors if index%2==0 else actors[::-1]):
            warm[actor] = decode(reply(actor),spec,actor,0)
            decode(reply(actor),spec,actor,1)
        same(tree_hash(read(folder/'warmups.json')),tree_hash(warm),'warmup inventory')
        blocks = []
        cycle = tuple(itertools.permutations(actors))
        for j in range(48):
            order = cycle[(index+j)%24]
            ticks = {a:decode(reply(a),spec,a,j+2) for a in order}
            # The unit is a measured interval. Only the score uses seconds per call.
            means = {a:t*TIMEBASE[0]/(TIMEBASE[1]*spec['count']*1e9) for a,t in ticks.items()}
            blocks.append(dict(order=order,means=means))
        for actor in actors:
            decode(reply(actor),spec,actor,50)
            same(reply(actor),'released','missing releases')
        same(stream.read(),'','extra records')
    balanced(blocks,actors,2)
    return blocks


def verify_leg(out,stage,direction,smoke,pair,dest,build,code,balanced,log_ratio):
    root = out/'fixtures'
    actors,roles,cases,oracle = layout(stage,direction,pair,smoke)
    index = {role:a for a,role in roles.items()}
    same(read(root/'pins.json'),dict(build=build,actors=roles,direction=direction,protocol=VERSION),'leg binding')
    same({p.name for p in root.iterdir()},{x['name'] for _,x in cases}|{'pins.json','complete.json'},'inventory')
    rows, scores = [], {}
    calls = 0
    for i,case in cases:
        name = case['name']
        spec = case_spec(dest,case,oracle[name],actors,roles,build['workers'])
        blocks = replay(root/name,spec,actors,i,balanced)
        calls += len(blocks)*spec['count']*len(actors)
        rows.append([name,sha(root/name/'raw.tsv.gz')])
        ns = {r:median(b['means'][index[r]] for b in blocks)*1e9 for r in code['ROLES']}
        scores[name] = code['score'](blocks,'means',index,log_ratio,ns)
    same(calls,98304 if smoke else 491328,'observations')
    same(read(root/'complete.json'),dict(timed_calls=calls,rows=rows),'leg receipt')
    return scores
