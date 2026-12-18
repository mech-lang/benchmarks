"""Summaries for review. These tables cannot alter a verifier or a comparison."""
import csv,gzip,json,math,sys
from pathlib import Path
from collections import defaultdict
from statistics import median
src=Path(sys.argv[1])
dest=Path(sys.argv[2])
dest.mkdir()
def read(name):
    with (src/name).open(newline="") as f:return list(csv.DictReader(f))
def save(name,rows):
    if not rows:raise ValueError(name)
    with (dest/name).open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

groups=defaultdict(list)
for row in read('known-report/cases.csv'):
    k=tuple(row[t] for t in ('panel','level','study','policy'))
    groups[k].append(row)
cold=[]
for k,group in sorted(groups.items()):
    for actor in ('A_mech','A_c','B_mech','B_c'):
        first=[int(r[actor+'_cold_ns']) for r in group]
        rss=[int(r[actor+'_rss_bytes']) for r in group]
        if min(first+rss)<=0:raise ValueError(k)
        cold.append(dict(panel=k[0],level=k[1],study=k[2],lifetime=k[3],arm=actor,
                         cases=len(group),isolated_ns_median=median(first),peak_bytes_median=median(rss),max_peak_bytes=max(rss)))
save('cold.csv',cold)
prices=[]
for k,group in sorted(groups.items()):
    for size in sorted({r['input_bytes'] if k[2] in ('size','contrast') else '' for r in group}):
        sel=[r for r in group if not size or r['input_bytes']==size]
        def count(field):return sum(float(r[field])<1 for r in sel)
        def paired(left,right):return sum(max(float(r[left]),float(r[right]))<1 for r in sel)
        def middle(field):return median(float(r[field]) for r in sel)
        prices.append(dict(panel=k[0],level=k[1],study=k[2],lifetime=k[3],input_bytes=size,
            cases=len(sel),A_lower=count('A_ratio'),B_lower=count('B_ratio'),B_tie=sum(float(r['B_ratio'])==1 for r in sel),
            B_both_orders=paired('B_mech_first','B_c_first'),B_both_visits=paired('B_visit_one','B_visit_two'),
            B_upper_below_one=count('B_upper'),B_faster_than_A=count('B_over_A'),
            B_faster_both_halves=paired('early_change','late_change'),
            B_over_A_median=middle('B_over_A'),C_over_C_median=middle('C_over_C'),
            regression_vs_A=sum(float(r['A_ratio'])<1<=float(r['B_ratio']) for r in sel),
            new_win_vs_A=sum(float(r['B_ratio'])<1<=float(r['A_ratio']) for r in sel)))
if sum(x['cases'] for x in prices)!=1238:raise ValueError("panel coverage")
save('panel-contrasts.csv',prices)
all_blocks=[]
for path in sorted((src/'results/level6-full').glob('session-*.jsonl.gz')):
    with gzip.open(path,'rt') as f:
        raw=[json.loads(s) for s in f]
    for row in raw[1:-1]:
        for i, b in enumerate(row['row']['blocks']):
            t=b['ns']
            all_blocks.append(dict(session=raw[0]['schedule']['session'],suite=row['suite'],case=row['case'],
                order=row['order'],block=i+1,first=b['order'][0],mech_ns=t['mech'],libdeflate_ns=t['libdeflate'],
                session_ratio=row['row']['paired_time_over_libdeflate']['mech']))
if len(all_blocks)!=7812:raise ValueError("blocks")
save("level6-blocks.csv",all_blocks)
bykey=defaultdict(list)
for r in all_blocks:
    for actor in ('mech','libdeflate'):
        bykey[r['suite'],r['case'],actor].append(float(r[actor+'_ns']))
stats=[]
for (g,n,a),v in sorted(bykey.items()):
    t=sorted(v)
    if len(t)!=84:raise ValueError("order coverage")
    split=max(range(21,64),key=lambda i: t[i]/t[i-1])
    stats.append(dict(suite=g,case=n,actor=a,middle_ns=median(v),minimum_ns=t[0],maximum_ns=t[-1],
                largest_central_gap_ratio=t[split]/t[split-1],below_gap_ns=t[split-1],above_gap_ns=t[split],
                early_cluster_count=split,late_cluster_count=len(t)-split))
save("level6-spread.csv",stats)
misses={tuple(r[k] for k in ('suite','case','order')) for r in read("formal-account/level6-bounds.csv") if r['decision']=='miss'}
for g,n,o in sorted(misses):
    items=[r for r in all_blocks if (r['suite'],r['case'],r['order'])==(g,n,o)]
    print("miss",g,n,o,len(items),"blocks",sum(r['session_ratio']>=1 for r in items)//2,"sessions at or above parity")
nonwins=json.loads((src/'results/level12-full/summary.json').read_bytes())['individual_leg_losses_and_ties']
save("all-actor-leg-misses.csv",[dict(**{k:v for k,v in row.items() if k!='absolute_ns'},**{k+'_ns':v for k,v in row['absolute_ns'].items()}) for row in nonwins])
