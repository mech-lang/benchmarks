"""Replay stored observations without executing or certifying the recorded binaries."""
import sys
import json
from pathlib import Path
from panels import measure, novel
from support import checked, same, sha, require
from account import read

def rows(file):
    return {tuple((int(r['level']),r['suite'],r['case'])):r for r in read(checked(file,measure.ORACLE))}

def parse(raw,case,streams):
    same(raw.with_suffix('.stderr').read_bytes(), b'', 'diagnostic output')
    expected = None
    if case['group'] in ('fixtures','silesia'):
        expected = streams[case['level'],case['group'],case['name']]
    return measure.check(raw,case,expected)

def case_rows(folder,streams):
    plan=json.loads((folder/'plan.json').read_bytes())
    same(plan['driver'],sha(Path(measure.__file__)),'reader')
    same(plan['oracle'],measure.ORACLE,'oracle')
    same(plan['version'],2,'timer')
    for i,(c,saved) in enumerate(zip(plan['cases'],read(folder/'medians.csv'),strict=True)):
        src=folder/f'{i}.raw'
        v=parse(src,c,streams)
        same(saved,{k:str(x) for k,x in v.items()},'all raw medians')
        ticks={}
        for line in src.read_text().splitlines():
            if line.startswith('batch '):
                r,_,arm,_,_,cost=map(int,line.split()[1:])
                ticks[r,arm]=cost
        for j,policy in enumerate(('reuse','fresh')):
            ratios=sorted(ticks[r,j]/ticks[r,j+2] for r in range(c['rounds']))
            lo,hi,diag='','','unresolved'
            if len(ratios)==12:
                lo,hi=ratios[2],ratios[-3]
                diag='below' if hi<1 else 'above' if lo>1 else 'unresolved'
            m=v[policy+'_mech_first']
            z=v[policy+'_c_first']
            record=dict(run=folder.name,level=c['level'],group=c['group'],name=c['name'],length=c['bytes'],
                        prefix=c['prefix_bytes'],policy=policy,mech_ns=v['mech_'+policy],c_ns=v['c_'+policy],
                        relative=v[policy],mech_startup_ns=v['mech_'+policy+'_startup_ns'],
                        c_startup_ns=v['c_'+policy+'_startup_ns'],mech_first=m,c_first=z,
                        split=(m<1)!=(z<1),paired_low=lo,paired_high=hi,diagnostic=diag,rss=v['peak_process_bytes'],
                        mech_bytes=v['mech_bytes'],c_bytes=v['c_bytes'],raw_sha256=sha(src),binary=plan['sha256'])
            yield {k:str(x) for k,x in record.items()}

def replay(root,name,report,count,streams):
    computed=[x for f in sorted((root/name).glob('*/plan.json')) for x in case_rows(f.parent,streams)]
    same(len(computed),count,'complete panel')
    for actual,expected in zip(computed, read(root/report), strict=True):
        same(actual,expected,'panel '+name)
    print(name,count,'lifetime rows verified')

def check_draw(folder):
    spec=json.loads(checked(folder/'protocol.json','9e0210f766e66092bc90df181bdff9e8085cbd61314bd23b80a7cb3d4d7d6b41').read_bytes())
    draw=checked(folder/'workloads.json','fedcca6b371facb9b1babf7999d36f739387ac9722adc60555a3c4de31f43cab')
    same(spec['main'],sha(Path(novel.__file__)),'generator')
    same(spec['reader'],sha(Path(measure.__file__)),'reader')
    seed=json.loads((folder/'seed.json').read_bytes())
    same(seed['protocol'],sha(folder/'protocol.json'),'draw')
    cases=[r for r,_,_ in novel.descriptors(spec,seed['seed'])]
    same(cases,json.loads(draw.read_bytes()),'seed replay')
    values={}
    for i,r in enumerate(cases):
        pair={}
        for arm in ('before','after'):
            v=parse(folder/f'{i}-{arm}.raw',r,{})
            pair[arm]=[v[k] for k in ('mech_sha','c_sha','mech_bytes','c_bytes')]
            values[arm,r['name'],str(r['level'])]={k:str(x) for k,x in dict(arm=arm,**v).items()}
        same(pair['before'],pair['after'],'unchanged streams')
    same(len(values),216,'draw coverage')
    for row in read(folder/'observations.csv'):
        same(values.pop((row['arm'],row['name'],row['level'])),row,'draw results')
    same(values,{},'no missing observations')
    print('draw',len(cases),'case-level pairs verified')

if __name__=='__main__':
    root=Path(sys.argv[1])
    streams=rows(root/'history/published-direct.csv')
    same(len(streams),186,'retained streams')
    for a in [('devpanel','devpanel/report.csv',768),('ab2','ab2-report.csv',1296),
              ('reserve-runs','reserve-runs/report.csv',696),('reserve-panel','reserve-panel/report.csv',768)]:
        replay(root,*a,streams)
    check_draw(root/'reserve-unseen')
    for directory,count in (v.split('=') for v in sys.argv[2:]):
        replay(root,directory,directory+'/report.csv',int(count),streams)
