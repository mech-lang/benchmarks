"""Build disjoint score cards. Input paths refer to the evidence tree, not working compilers."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys


def insist(test, why):
    if not test:
        raise ValueError(why)


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def emit(path, records):
    with path.open('x', newline='') as sink:
        writer = csv.DictWriter(sink,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


def identifier(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def register(phase, condition, reference, name, number, split=False, interval='', unit='ratio'):
    value = float(number)
    threshold = 0.0 if unit=='percent' else 1.0
    insist(value==value and -100<value<1e6 and (unit=='percent' or value>0), name)
    status = 'lower' if value<threshold else 'higher' if value>threshold else 'equal'
    key = (phase, condition)
    raw = (key, reference, name)
    insist(raw not in seen, f'duplicate {raw!r}')
    seen.add(raw)
    row = dict(run=phase,condition=condition,reference=reference,case=name,metric=unit,value=number,
               point=status,order_split=split,interval=interval)
    rows.append(row)
    totals[key][status]+=1
    totals[key]['split']+=bool(split)
    totals[key]['unresolved']+=interval not in ('below','above','simultaneous')


def split(row):
    return (float(row['mech_first']) < 1) != (float(row['c_first']) < 1)


def historical(data):
    public=read(data/'history/published-direct.csv')
    warm=read(data/'history/published-fixtures.csv')
    insist((len(public),len(warm))==(186,324), 'published coverage')
    for r in public:
        register('published-direct',r['level']+' '+r['suite'],r['first'],r['case'],r['ratio'])
    for r in warm:
        register('published-warm',r['level']+' '+r['direction'],'paired',r['case'],r['ratio'],split(r))
    prior=data/'prior'
    v=prior/'release-verdict.json'
    insist(identifier(v)=='0edd8f5a20c64366ac2e05468f29fd9ccc93961d7367981b76fc54316a2f5d61', 'retained verdict')
    rejected=json.loads(v.read_bytes())
    insist(rejected['overall']=='rejected' and not rejected['level12']['passed'], 'prior rejection')
    old=read(prior/'release-l12.csv')
    errors={(r['suite'],r['session'],r['order'],r['case']):r['result']['change_percent']['archive/libdeflate']
            for r in rejected['level12']['failed']}
    insist(len(old)==len(errors)==22 and rejected['level12']['individual_nonwins']==43, 'old misses')
    for r in old:
        score=errors[r['suite'],r['session'],r['traversal'],r['case']]
        insist(abs(float(r['scored_slowdown_pct'])-score)<1e-10 and score>=0, 'scored percentage')
    old6 = [r for r in read(prior/'release-ratios.csv') if r['level']=='6']
    insist(len(old6)==186,'old simultaneous gates')
    for r in old6:
        insist(int(r['observations'])==21,'L6 cohorts')
        register('rejected-06','6 '+r['order'],r['group'],r['case'],r['simultaneous_upper'],False,'simultaneous','upper')
    for key,counts in sorted(rejected['level12']['counts'].items()):
        k=('rejected-06','12 '+key)
        totals[k].update(dict(lower=counts['wins'],higher=counts['losses'],equal=counts['ties'],
                              unresolved=counts['wins']+counts['losses']+counts['ties']))
    for (suite,session,order,case),v in sorted(errors.items()):
        rows.append(dict(run='rejected-06',condition='12 '+suite+'/'+session+'/'+order,reference='paired',
                         case=case,metric='percent',value=v,point='higher',order_split='',interval=''))
    zeros=read(prior/'zero-ticks.csv')
    count=Counter()
    for g in zeros:
        hit=rejected['level12']['zero_ticks'][g['leg']][g['case']+'/'+g['slot']]
        insist(hit=={'count':int(g['count']),'first_sample':int(g['first_sample'])}, 'zero records')
        count[g['actor'].lower()]+=hit['count']
    insist(len(zeros)==72 and sorted(count.values())==[147731,164433], 'historic clocks')


def clocks(folder, data, dest, full):
    groups=read(data/folder/'groups.csv')
    cases=read(data/folder/'crossed.csv')
    n=486 if full else 48
    insist(len(cases)==n and len(groups)==(3888 if full else 72), 'clocks')
    by_id={(r['session']+'/'+r['order']+'-'+r['leg'],r['case'],r['slot']):r for r in groups}
    insist(len(by_id)==len(groups),'distinct slots')
    repairs=[]
    for r in read(data/'prior/zero-ticks.csv'):
        row=by_id[r['leg'],r['case'],r['slot']]
        insist(r['actor'].lower()==row['actor'].lower() and int(row['calls'])==48*512,'historical identity')
        repairs.append(r|dict(new_batches=row['blocks'],new_calls=row['calls'],min_batch_ticks=row['minimum']))
    emit(dest/(folder+'-clocks.csv'), repairs)
    insist(min(int(row['minimum']) for row in groups)>0, 'positive group minima')
    if full:
        insist(sum(int(row['calls']) for row in groups)==5895936,'call count')
    for r in cases:
        register(folder,r['session']+' '+r['order'],'paired',r['case'],r['change_percent'],unit='percent')
    print(folder,len(cases),'scores, leg misses',sum(int(r['leg_misses']) for r in cases),
          'minimum ticks',min(int(r['minimum']) for r in groups))


def measured(path, tag):
    for r in read(path):
        insist(str(split(r))==r['split'], 'order split')
        register(tag,r['run']+' '+r['group']+' '+r['policy'],r['length'],r['name'],r['relative'],
                 split(r),r['diagnostic'])


def ablation(path, dest, label):
    by_key=defaultdict(dict)
    for row in read(path):
        trial, arm, suite=row['run'].split('-',2)
        insist(arm==('before' if trial in ('1','4') else 'after'),'ABBA')
        key=(suite,row['policy'],row['name'],row['length'])
        insist(trial not in by_key[key],'duplicate trial')
        by_key[key][trial]=row
    comparisons=[]
    for (suite,lifetime,name,length),q in sorted(by_key.items()):
        insist(set(q)==set('1234'), 'incomplete crossover')
        for i,j in [('1','2'),('4','3')]:
            a,b=q[i],q[j]
            insist((a['mech_bytes'],a['c_bytes'])==(b['mech_bytes'],b['c_bytes']), 'size')
            ratio=float(b['mech_ns'])/float(a['mech_ns'])
            comparisons.append(dict(suite=suite,policy=lifetime,case=name,length=length,off=i,on=j,
                before_ns=a['mech_ns'],after_ns=b['mech_ns'],on_over_off=ratio,
                before_c_ns=a['c_ns'],after_c_ns=b['c_ns'],before_relative=a['relative'],
                after_relative=b['relative'],after_split=b['split'],before_peak_process=a['rss'],
                after_peak_process=b['rss'],regressed=ratio>1))
    emit(dest/(label+'-ablation.csv'),comparisons)


def drawn(data, dest):
    out=[]
    d=data/'reserve-unseen'
    a=read(d/'observations.csv')
    insist(identifier(d/'observations.csv')=='eb3f2e5fd70ff0a7244b97e3ddd4464995de9d78229e3f4a8e196eb55e3caa75','draw')
    cases={(r['level'],r['name'],r['arm']):r for r in a}
    insist(len(cases)==len(a)==216,'pairs')
    for (level,name,arm),r in sorted(cases.items()):
        b=cases[level,name,'before']
        insist(all(b[k]==r[k] for k in ('level','bytes','input','prefix','mech_bytes','mech_sha','c_bytes','c_sha','rounds','offset')),'identity')
        for h in ('reuse','fresh'):
            ratio=float(r['mech_'+h])/float(r['c_'+h])
            insist(abs(ratio-float(r[h]))<1e-10,'ratio')
            split=(float(r[h+'_mech_first'])<1)!=(float(r[h+'_c_first'])<1)
            register('novel-'+arm,level+' '+h,'libdeflate',name,ratio,split)
            if arm=='after':
                rel=float(r['mech_'+h])/float(b['mech_'+h])
                out.append(dict(level=level,name=name,context=h,bytes=r['bytes'],before_ns=b['mech_'+h],
                    after_ns=r['mech_'+h],before_vs_c=b[h],after_vs_c=ratio,after_over_before=rel,
                    regressed=rel>1,after_split=split))
    emit(dest/'drawn-ablation.csv',out)


if __name__=='__main__':
    data,dest=map(Path,sys.argv[1:3])
    dest.mkdir()
    totals=defaultdict(Counter)
    rows,seen=[],set()
    historical(data)
    clocks('cohort-1',data,dest,False)
    if 'full' in sys.argv:
        clocks('clock-v2-frozen',data,dest,True)
    for name,file in [('rebuilt','devpanel/report.csv'),('context','ab2-report.csv')]:
        measured(data/file,name)
    ablation(data/'ab2-report.csv',dest,'context')
    if 'reserve' in sys.argv:
        measured(data/'reserve-runs/report.csv','reserve')
        ablation(data/'reserve-runs/report.csv',dest,'reserve')
    if 'candidate' in sys.argv:
        measured(data/'reserve-panel/report.csv','reserve-package')
    if 'draw' in sys.argv: drawn(data,dest)
    if 'candidate-clock' in sys.argv: clocks('cohort-reserve',data,dest,False)
    if 'extra' in sys.argv:
        measured(data/'full-sets/report.csv','full-files')
    if 'controls' in sys.argv:
        measured(data/'host-timed/report.csv','host-controls')
        measured(data/'full-six/report.csv','full-six')
    if 'twelve' in sys.argv:
        measured(data/'full-twelve/report.csv','full-twelve')
    if 'direct' in sys.argv:
        clocks('cohort-direct',data,dest,False)
        measured(data/'direct-runs/report.csv','direct')
        ablation(data/'direct-runs/report.csv',dest,'direct')
    if 'startup' in sys.argv:
        measured(data/'startup-runs/report.csv','wave')
    summary=[]
    for (run,condition),counts in totals.items():
        summary.append(dict(run=run,condition=condition,lower=counts['lower'],equal=counts['equal'],
            higher=counts['higher'],split=counts['split'],no_resolved_interval=counts['unresolved']))
    emit(dest/'points.csv',rows)
    emit(dest/'nonwins-or-split.csv',[r for r in rows if r['point']!='lower' or r['order_split']])
    emit(dest/'scorecard.csv',summary)
    print(len(rows),'individual points including only losses for rejected Level 12')
