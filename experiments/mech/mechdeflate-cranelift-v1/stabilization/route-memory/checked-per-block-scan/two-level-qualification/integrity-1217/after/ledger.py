"""Retain each paired observation, its comparator and ambiguity separately."""
from pathlib import Path
import sys
from account import read, emit, insist, ablation

root, out = map(Path,sys.argv[1:])
out.mkdir()
ablation(root/'tree-runs/report.csv',out,'tree')
counts = []
open_rows = []
for name,expected in [('tree',696),('demand',960),('reference',960)]:
    rows = read(root/(name+'-runs')/'report.csv')
    insist(len(rows)==expected,'incomplete comparison')
    for run,group,policy in sorted(set((r['run'],r['group'],r['policy']) for r in rows)):
        part = [r for r in rows if (r['run'],r['group'],r['policy'])==(run,group,policy)]
        below = equal = above = lo = hi = split = 0
        for r in part:
            ratio = float(r['relative'])
            insist(0 < ratio < float('inf'), 'ratio')
            below += ratio < 1
            equal += ratio == 1
            above += ratio > 1
            split += r['split']=='True'
            lo += r['diagnostic']=='below'
            hi += r['diagnostic']=='above'
            if ratio>=1 or r['diagnostic']!='below' or r['split']=='True':
                open_rows.append(dict(experiment=name,**r))
        counts.append(dict(experiment=name,run=run,group=group,policy=policy,n=len(part),below=below,
                           equal=equal,above=above,split=split,interval_below=lo,
                           interval_above=hi,unresolved=len(part)-lo-hi))
emit(out/'scores.csv', counts)
emit(out/'open.csv', open_rows)
print(len(counts),'cohorts;',len(open_rows),'losses, order splits or unresolved rows')
