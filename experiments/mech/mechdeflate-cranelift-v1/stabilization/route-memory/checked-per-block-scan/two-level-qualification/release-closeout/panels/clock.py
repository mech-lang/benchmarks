"""Full fixture timing integrity rehearsal. Never creates a release verdict."""
from collections import defaultdict
from pathlib import Path
import csv
import gzip
import sys

import references
from batch_v2 import build, collect, protocol, verify
from campaign_stats import balanced_cycles, paired_log
from support import read, require, same, sha, tree_hash, write


def csv_output(path, rows, create):
    if create:
        with path.open('x') as sink:
            writer = csv.DictWriter(sink, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
    with path.open() as sink:
        same(list(csv.DictReader(sink)), [{k:str(v) for k,v in r.items()} for r in rows], path.name)


def tally(root, name, session, order, leg):
    # verify_leg already required exactly one acknowledgement per actor,
    # in order, after that actor's postflight batch.
    clocks = []
    bins = defaultdict(list)
    spec = read(root/name/'spec.json')
    with gzip.open(root/name/'raw.tsv.gz','rt') as stream:
        for line in stream:
            parts = line.split()
            if len(parts)==2:
                same(parts[1], 'released', 'two-field record')
                continue
            if parts[2]=='B' and 2<=int(parts[3])<50:
                slot,role,_,_,ticks,count = parts[:6]
                same(role, spec['workers'][slot]['role'], 'slot')
                same(int(count), spec['count'], 'calls')
                bins[role,slot].append(int(ticks))
    same(len(bins), 4, 'actors')
    for (role,slot),ticks in bins.items():
        same(len(ticks), 48, 'batches')
        require(min(ticks)>0, 'clock')
        clocks.append(dict(session=session, order=order, leg=leg, case=name, actor=role,
                           slot=slot, blocks=len(ticks), calls=len(ticks)*spec['count'], minimum=min(ticks)))
    return clocks


def rehearse(mode, stage, previous, corpus, history, package, workers, out):
    require(mode in ('plan', 'collect', 'verify'), 'operation')
    code, old, *_ = references.level12(stage, previous, corpus, history)
    binding = build.binding(workers, package)
    steps = []
    for session, jobs in old['schedule'].items():
        for step in jobs:
            order = step['order']
            pair = {s:'F' if r=='previous' else 'archive' for s,r in step['slots'].items()}
            actors, roles, cases, oracle = protocol.layout(stage, order, pair, False)
            specs = [protocol.case_spec(workers, case, oracle[case['name']], actors, roles, binding['workers'])
                     for _,case in cases]
            same(len(specs), 81, 'inventory')
            steps.append(dict(session=session, order=order, leg=step['leg'], pair=pair,
                              cases=tree_hash(specs), calls=sum(s['count'] for s in specs)*48*4))
    same(len(steps), 12, 'schedule')
    pin = dict(scope='fixture rehearsal only', driver=sha(Path(__file__)), binding=binding, steps=steps)
    if mode == 'plan':
        out.mkdir()
        write(out/'plan.json', pin)
        print('frozen', sha(out/'plan.json'))
        return
    same(read(out/'plan.json'), pin, 'precommit')
    create = mode == 'collect'
    crossed = defaultdict(list)
    clocks, rows = [], []
    run = collect.collect_leg if create else verify.verify_leg
    for step in steps:
        session, order, leg = (step[k] for k in ('session','order','leg'))
        folder = out/session/(order+'-'+leg)
        if create:
            folder.mkdir(parents=True)
        scores = run(folder, stage, order, False, step['pair'], workers, binding, code, balanced_cycles, paired_log)
        crossed[session,order].append(scores)
        root = folder/'fixtures'
        # The replay above checks every record. Independently tally actual
        # spans by role, including all the former sub-clock cases.
        for name in scores:
            clocks.extend(tally(root, name, session, order, leg))
        same(build.binding(workers, package), binding, 'worker binding')
        print(session,order,leg,len(scores),flush=True)
    key = 'archive/libdeflate'
    for (session,order),pair in crossed.items():
        same(len(pair), 2, 'crossed legs')
        for name,total in code['combine'](pair).items():
            rows.append(dict(session=session, order=order, case=name,
                             change_percent=total['change_percent'][key],
                             leg_misses=sum(p[name]['logs'][key]>=0 for p in pair)))
    same(len(rows), 486, 'paired scores')
    same(len(clocks), 3888, 'group count')
    same(sum(c['calls'] for c in clocks), 5895936, 'timed calls')
    same(sum(c['blocks'] for c in clocks), 186624, 'elapsed intervals')
    csv_output(out/'crossed.csv', rows, create)
    csv_output(out/'groups.csv', clocks, create)
    print('minimum ticks', min(c['minimum'] for c in clocks), 'paired misses',
          sum(row['change_percent']>=0 for row in rows), 'leg misses', sum(row['leg_misses'] for row in rows))


if __name__ == '__main__':
    rehearse(sys.argv[1], *(Path(x).resolve() for x in sys.argv[2:]))
