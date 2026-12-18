"""Compare each same-input trial, preserving order effects, predictions and exact outputs."""
import sys
from pathlib import Path
from account import read, emit, insist
root,src,dest=map(Path,sys.argv[1:])
groups={}
for r in read(src):
 key=r['name'],int(r['length'])
 insist(key not in groups,'duplicate inventory entry')
 groups[key]=r
insist(len(groups)==120 and len({x[0] for x in groups})==12 and len({x[1] for x in groups})==10,'length probe grid')
observations=[]
summary=[]
for trial,(old,new) in enumerate(((1,2),(4,3)),1):
 def load(tag):
  rows=read(root/tag/'medians.csv')
  data={(r['name'],int(r['bytes'])):r for r in rows}
  insist(len(data)==len(rows)==120 and set(data)==set(groups),'input grid')
  return data
 left,right=load(f'{old}-before-sizes'),load(f'{new}-after-sizes')
 for key in sorted(left):
  a,b=left[key],right[key]
  for x in ('input','prefix','bytes','name','mech_sha','c_sha','mech_bytes','c_bytes','level','group','cap','rounds'):
   insist(a[x]==b[x],f'{key} inconsistent {x}')
  row=groups[key]
  insist(row['input_hash']==a['input'] and row['digest']==a['mech_sha'],'independent capture')
  for policy in ['reuse','fresh']:
   z=[float(r['mech_'+policy]) for r in (a,b)]
   c=[float(r['c_'+policy]) for r in (a,b)]
   insist(min(z+c)>0,'elapsed')
   observations.append(dict(trial=trial,policy=policy,name=key[0],length=key[1],
    distinct=int(row['distinct']),before=z[0],after=z[1],peer_before=c[0],peer_after=c[1],
    relative=z[1]/z[0],against_peer=z[1]/c[1],peer_drift=c[1]/c[0],
    checksum=a['mech_sha'],input=a['input']))
 for policy in ['reuse','fresh']:
  for size in sorted({k[1] for k in groups}):
   for wide in [False,True]:
    subset=[r for r in observations if r['policy']==policy and r['trial']==trial and r['length']==size and (r['distinct']>=80)==wide]
    if not subset:continue
    def total(k):return sum(r[k] for r in subset)
    summary.append(dict(trial=trial,policy=policy,length=size,distinct='>=80' if wide else '<80',
      cases=len(subset),lower=sum(r['relative']<1 for r in subset),below_c=sum(r['against_peer']<1 for r in subset),
      ratio=total('after')/total('before'),peer_drift=total('peer_after')/total('peer_before'),versus_c=total('after')/total('peer_after')))
insist(len(observations)==480,'all size-by-policy pairs')
emit(dest/'wave-observations.csv',observations)
emit(dest/'wave-summary.csv',summary)
for r in summary:
 if r['policy']=='reuse' and r['length']>=524288 and r['distinct']=='>=80':
  print(r['trial'],r['length'],r['lower'],r['cases'],round(r['ratio'],3),round(r['peer_drift'],3),round(r['versus_c'],3))
