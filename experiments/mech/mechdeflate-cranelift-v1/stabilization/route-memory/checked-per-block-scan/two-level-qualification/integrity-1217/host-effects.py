"""Per-case controls. Keep the bracketing baseline readings distinct."""
from account import read,emit,insist
from collections import Counter
from pathlib import Path
from statistics import median
import sys

data,dest=map(Path,sys.argv[1:3])
def collect(name):
    d=data/'host-timed'/name
    records=read(d/'medians.csv')
    found={(r['name'],r['bytes']):r for r in records}
    insist(len(found)==len(records)==(120 if name.endswith('sizes') else 81),'case set')
    return found

def compare(a,b,label,kind):
    left,right=collect(a),collect(b)
    insist(left.keys()==right.keys(),'workload')
    for key,row in left.items():
        other=right[key]
        for field in ['level','group','input','prefix','cap','offset','rounds','mech_sha','c_sha','mech_bytes','c_bytes']:
            insist(row[field]==other[field],field+' '+str(key))
        for life in ('reuse','fresh'):
            x,y=(float(r['mech_'+life]) for r in (row,other))
            def split(r):
                return (float(r[life+'_mech_first'])<1)!=(float(r[life+'_c_first'])<1)
            yield dict(change=kind,trial=label,level=row['level'],case=key[0],length=key[1],policy=life,
                    off=a,on=b,off_ns=x,on_ns=y,on_over_off=y/x,slower=y>x,off_vs_C=row[life],
                    on_vs_C=other[life],off_split=split(row),on_split=split(other),input=row['input'],
                    mech_stream=row['mech_sha'])

effects=[]
for trial,(off,on) in enumerate([('1-baseline','2-live'),('4-baseline','3-live')],1):
    for suffix in ['-6-fixtures','-12-fixtures']:
        x=list(compare(off+suffix,on+suffix,trial,'skip-unused-slots'))
        effects.extend(x)
        for life in ('reuse','fresh'):
            times=[r['on_over_off'] for r in x if r['policy']==life]
            print('slots',trial,suffix,life,sum(t<1 for t in times),len(times),round(median(times),4))
facts={(r['name'],r['length']):r for r in read(data/'review/boundaries.csv')}
insist(len(facts)==120,'sizes')
for kind,off in [('indexed','5-serial-6-sizes'),('sliding','6-no-sliding-6-sizes')]:
    for trial,on in enumerate(('4-baseline-6-sizes','7-baseline-6-sizes'),1):
        x=list(compare(off,on,trial,kind))
        effects.extend(x)
        for s in x:
            f=facts[s['case'],s['length']]
            insist(s['input']==f['input_hash'] and s['mech_stream']==f['digest'],'trace')
        for n in ('1048576','1048577'):
            for life in ('reuse','fresh'):
                q=[r for r in x if r['length']==n and r['policy']==life]
                print(kind,trial,n,life,'faster',sum(r['on_over_off']<1 for r in q),
                     'ratio of sums',round(sum(r['on_ns'] for r in q)/sum(r['off_ns'] for r in q),4))
insist(len(effects)==1608,'comparison rows')
emit(dest/'host-effects.csv',effects)
