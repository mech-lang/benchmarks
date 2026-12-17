"""Join timing and untimed instrumentation by exact bytes, across all three boundaries."""
from account import read, emit, insist
from pathlib import Path
from statistics import median
from collections import Counter
import sys

base=Path(sys.argv[1])
trace={(r['name'],r['bytes']):r for r in read(base/'probes/observed/counts.csv') if r['group']=='sizes'}
threads={(r['name'],r['length'],r['fail']):r for r in read(base/'probes/faults/threads.csv')}
stats={r['case']:r for r in read(base/'prior/level6-boundary.csv')}
records=[]
for r in read(base/'devpanel/6-sizes/medians.csv'):
    k=r['name'],r['bytes']
    probes=trace[k]
    on,denied=threads[k+('0',)],threads[k+('1',)]
    insist((probes['src'],probes['prefix'])==(r['input'],r['prefix']),'misjoin')
    insist(on['output']==denied['output']==probes['output']==r['mech_sha'],'fallback')
    insist(int(denied['workers_created'])==int(denied['index_workers'])==0,'thread refusal')
    d=int(stats[k[0]]['distinct_first_512'])
    route='parallel epoch index' if int(on['index_workers']) else ('parallel sliding history' if int(on['workers_created']) else 'no worker launch')
    records.append(dict(name=k[0],length=int(k[1]),distinct=d,observed=route,physical_threads=on['workers_created'],
           index_workers=on['index_workers'],work=probes['work'],allocations=probes['allocations'],zeroed=probes['zero_bytes'],
           copied=probes['copied'],scratch_peak=probes['peak_payload'],mech_rss=probes['rss'],compressed=probes['compressed'],
           digest=on['output'],input_hash=r['input'],mech_ns=r['mech_reuse'],peer_ns=r['c_reuse'],
           mech_fresh_ns=r['mech_fresh'],peer_fresh_ns=r['c_fresh']))
insist(len(records)==len(trace)==120 and len(threads)==240,'coverage')
rows=sorted(records,key=lambda r:(r['length'],r['name']))
emit(Path(sys.argv[2]),rows)
print('length; ratio of sums, reuse and fresh; actual workers')
for n in sorted({r['length'] for r in rows}):
    group=[r for r in rows if r['length']==n]
    insist(len(group)==12,'missing data')
    def total(field):
        return sum(float(r[field]) for r in group)
    print(n,*(round(total('mech'+s)/total('peer'+s),5) for s in ('_ns','_fresh_ns')),dict(Counter(r['observed'] for r in group)))
print('case; diversity; side; elapsed ms; work; peak payload')
for name in sorted(stats):
    for row in rows:
        if row['name']==name and row['length']>=1048576:
            print(name,row['distinct'],row['length'],round(float(row['mech_ns'])/1e6,4),row['work'],row['scratch_peak'])
