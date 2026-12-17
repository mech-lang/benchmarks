"""Repeat the three broken clock cases and five failed fixture cases. No admission to qualification."""
from collections import defaultdict
import csv
import gzip
from pathlib import Path
from statistics import median
import sys

from support import read, same, sha, write, require
import references
from campaign_stats import balanced_cycles, paired_log
from batch_v2 import build, protocol, collect, verify

TINY = {'empty','one-stored','seven-stored-prefix'}
ISSUES = {'prefix-random-33027','prefix-random-4096','16384-distribution-change',
          'prefix-random-16384','prefix-random-8192'}


def run(mode, stage, previous, corpus, history, package, workers, out):
    require(mode in ('plan','collect','verify'),'operation')
    code, old, *_ = references.level12(stage,previous,corpus,history)
    binding = build.binding(workers,package)
    visits = []
    for session,steps in old['schedule'].items():
        for step in steps:
            order = step['order']
            pair = {s:'F' if r=='previous' else 'archive' for s,r in step['slots'].items()}
            actors, roles, cases, oracle = protocol.layout(stage,order,pair,False)
            for i,case in cases:
                name = case['name']
                if name in TINY | ISSUES:
                    spec = protocol.case_spec(workers,case,oracle[name],actors,roles,binding['workers'])
                    visits.append(dict(session=session,order=order,leg=step['leg'],index=i,
                                       actors=list(actors),roles=roles,spec=spec))
    same(len(visits),96,'case count')
    plan = dict(kind='development only',binding=binding,visits=visits,driver=sha(Path(__file__)))
    if mode=='plan':
        out.mkdir()
        write(out/'plan.json',plan)
        print('diagnostic schedule',sha(out/'plan.json'))
        return
    same(read(out/'plan.json'),plan,'precommit')
    pairs = defaultdict(list)
    rows, groups = [],[]
    for v in visits:
        spec = v['spec']
        name = spec['name']
        session, order, leg = v['session'],v['order'],v['leg']
        path = out/session/(order+'-'+leg)/name
        actors = tuple(v['actors'])
        if mode=='collect':
            path.parent.mkdir(parents=True,exist_ok=True)
            collect.collect_case(path,spec,actors,v['index'])
        blocks = verify.replay(path,spec,actors,v['index'],balanced_cycles)
        resolve = {role:a for a,role in v['roles'].items()}
        ns = {role:median(b['means'][slot] for b in blocks)*1e9 for role,slot in resolve.items()}
        scores = code['score'](blocks,'means',resolve,paired_log,ns)
        pairs[session,order,name].append(scores)
        if name in TINY:
            with gzip.open(path/'raw.tsv.gz','rt') as f:
                records=[line.split() for line in f]
            for role in ('F','roc'):
                ticks=[int(r[4]) for r in records if r[1:3]==[role,'B'] and 2<=int(r[3])<50]
                same(len(ticks),48,'affected blocks')
                groups.append(dict(session=session,order=order,leg=leg,case=name,actor=role,slot=resolve[role],
                                   blocks=len(ticks),calls=len(ticks)*spec['count'],minimum=min(ticks)))
        print(session,order,leg,name,round(ns['archive']/ns['libdeflate'],4),flush=True)
    same(build.binding(workers,package),binding,'recheck')
    same(len(groups),72,'affected groups')
    for (session,order,name),entries in pairs.items():
        same(len(entries),2,'crossed')
        merged = code['combine']([{name:v} for v in entries])[name]
        k = 'archive/libdeflate'
        rows.append(dict(session=session,order=order,case=name,
                         change_percent=merged['change_percent'][k],
                         leg_misses=sum(v['logs'][k]>=0 for v in entries)))
    same(len(rows),48,'diagnostic scores')
    for filename,table in [('groups',groups),('crossed',rows)]:
        if mode=='collect':
            with (out/(filename+'.csv')).open('x') as f:
                w=csv.DictWriter(f,fieldnames=table[0])
                w.writeheader()
                w.writerows(table)
        else:
            with (out/(filename+'.csv')).open() as f:
                same(list(csv.DictReader(f)),[{k:str(v) for k,v in r.items()} for r in table],'replay')
    print('affected groups',len(groups),'blocks',sum(g['blocks'] for g in groups),
          'minimum ticks',min(g['minimum'] for g in groups),
          'crossed misses',sum(v['change_percent']>=0 for v in rows))


if __name__=='__main__':
    run(sys.argv[1],*(Path(x).resolve() for x in sys.argv[2:]))
