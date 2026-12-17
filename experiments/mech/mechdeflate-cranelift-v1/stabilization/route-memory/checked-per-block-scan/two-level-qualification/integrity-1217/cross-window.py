"""Compare the matched pairs only. Preserve both one-sided leg failures too."""
from pathlib import Path
from collections import Counter
from statistics import median
import csv,sys
def read(d):
    raw=list(csv.DictReader(open(Path(d)/'crossed.csv')))
    rows={(r['session'],r['order'],r['case']):r for r in raw}
    if len(rows)!=len(raw) or len(raw)!=48: raise ValueError(d)
    print(d,sum(float(r['change_percent'])<0 for r in rows.values()),'of',len(rows),
        'leg failures',sum(int(r['leg_misses']) for r in raw))
    return rows
a,b=map(read,sys.argv[1:3])
if a.keys()!=b.keys(): raise ValueError('schedule')
for case in sorted(set(k[2] for k in b)):
    u,v=[[float(d[k]['change_percent']) for k in d if k[2]==case] for d in (a,b)]
    print(case,*[('%d/6, median %+.3f%%'%(sum(i<0 for i in x),median(x))) for x in (u,v)])
