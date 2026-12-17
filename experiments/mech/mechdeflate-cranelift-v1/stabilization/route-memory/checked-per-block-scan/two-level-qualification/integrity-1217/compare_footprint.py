from account import insist, read, emit
from pathlib import Path
import sys
a,b,dest=map(Path,sys.argv[1:])
out=[]
for x,y in zip(read(a),read(b),strict=True):
    row={}
    for key in ('level','group','name','bytes','src','prefix','output','compressed'):
        insist(x[key]==y[key],key+' '+x['name'])
        row[key]=x[key]
    for key in ('copied','allocations','peak_payload','requested_bytes','work','mapped','faults','zero_bytes','rss'):
        u,v=int(x[key]),int(y[key])
        row[key+'_before']=u
        row[key+'_after']=v
        row[key+'_change']=v-u
    out.append(row)
insist(len(out)==354,'coverage')
emit(dest,out)
for lev in ['6','12']:
    bylevel=[r for r in out if r['level']==lev]
    print(lev,len(bylevel),'copies saved',sum(-r['copied_change'] for r in bylevel),'peak higher',sum(r['peak_payload_change']>0 for r in bylevel))
for name in ('x-ray','prefix-random-33027','prefix-random-4096'):
    row,=[r for r in out if r['name']==name and r['level']=='12']
    print(name,*[row[a] for a in ['copied_before','copied_after','peak_payload_change','allocations_change']])
