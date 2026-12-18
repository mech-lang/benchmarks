"""Replay the original paired statistic on retained raw development panels."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import permutations,product
from math import expm1,log,fsum,isfinite,isclose
from statistics import median
import csv,sys,json
# Published alongside the existing independent fixture replay.
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'next'))
import subpanel
from recount import check,load,digest

def files(folder,archive,expected):
    pin=folder/'plan.json'
    check(digest(pin)==expected,'file schedule hash')
    plan=load(pin)
    check(set(plan['inputs'])=={'x-ray'} and plan['archive']==archive,'input and package')
    check(len({w['sha256'] for w in plan['workers'].values()})==3,'distinct programs')
    ids=set(product(('session-1','session-2','session-3'),('forward','reverse'),('A','B')))
    expected=plan['oracle']['x-ray']['libdeflate']
    scores=defaultdict(dict)
    for session,schedule in plan['schedule'].items():
        for step in schedule:
            d,l=step['order'],step['leg']
            ids.remove((session,d,l))
            roster={k:('F' if v=='previous' else 'archive') for k,v in step['slots'].items()}|{'libdeflate':'libdeflate'}
            order=list(roster)
            if d=='reverse':order.reverse()
            base=folder/session/(d+'-'+l)
            check(load(base/'silesia-binding.json')==dict(slots={s:plan['workers'][actor] for s,actor in roster.items()},order=order),'worker identities')
            check(load(base/'independent-inflation.json')=={'x-ray':dict.fromkeys(order,expected)},'stream identities')
            row=load(base/'silesia-observations'/'x-ray.json')
            rounds=row['blocks']
            check(Counter(tuple(b['order']) for b in rounds)==Counter(permutations(order)),'complete rotation')
            for times in [row['warmup_ns'],*(b['ns'] for b in rounds)]:
                check(set(times)==set(order) and all(type(t)==int and t>0 for t in times.values()),'durations')
            slot=next(k for k,v in roster.items() if v=='archive')
            logs=[log(b['ns'][slot]/b['ns']['libdeflate']) for b in rounds]
            scores[session,d][l]=(slot, fsum(logs)/len(logs))
    check(not ids,'missing full-file legs')
    rows=load(folder/'scores.json')
    for row in rows:
        legs=scores.pop((row['session'],row['order']))
        check(row['case']=='x-ray' and legs['A'][0]!=legs['B'][0],'swap')
        pct=100*expm1(fsum(x[1] for x in legs.values())/2)
        check(isfinite(pct) and abs(row['change_percent']-pct)<1e-10,'paired score')
        check(sum(t>=0 for _,t in legs.values())==row['leg_misses'],'leg count')
    check(not scores,'file score coverage')
    return rows

def tally(short,extra):
    cases=defaultdict(list)
    with (short/'crossed.csv').open() as f:
        table=list(csv.DictReader(f))
    for row in [*table,*extra]:
        if row['case'] in ('empty','one-stored','seven-stored-prefix'):continue
        cases[row['case']].append(row)
    for name,rows in sorted(cases.items()):
        check(len(rows)==6,'traversal coverage')
        x=[float(r['change_percent']) for r in rows]
        print(name,sum(t<0 for t in x),'of 6, leg misses',sum(int(r['leg_misses']) for r in rows),'range %+.4f to %+.4f'%(min(x),max(x)))
    return cases

import hashlib,random
from importlib.util import spec_from_file_location, module_from_spec
from panels import measure

def module(path):
    s=spec_from_file_location('development_draw',path)
    m=module_from_spec(s)
    s.loader.exec_module(m)
    return m

def safety(root,arm,archive):
    d=root/'equality'/arm
    for name in ('production-consumer','stack-boundary','boundaries','bounded'):
        info=load(d/'public'/(name+'.json'))
        check(info['archive']==archive and len(info['binary'])==64,'test identity')
    check((d/'limit.log').read_text()=='stream verified\n','service ceiling')
    info=(d/'public/production-consumer.log').read_text()
    work=[int(line.split()[-1]) for line in info.splitlines() if line.startswith('level 12, 200003 input bytes, work boundary ')]
    check(len(work)==1 and 0<work[0]<=1560493937669909,'work threshold')
    check('level 12, 200003 input bytes, backing boundary 8860612' in info,'backing')
    source=root/'variants/stream-qualification.py'
    draw=module(source)
    binaries={}
    for key in ('before','after'):
        h=(d/(key+'.sha')).read_text().splitlines()
        check(h[0].split()[0]==(archive if key=='after' else load(root/'direct-lib/manifest.json')['archive_sha256']),'linked archive')
        binaries[key]=h[1].split()[0]
    for level in (6,12):
        folder=d/('draw-'+str(level))
        roll=load(folder/'draw.json')
        spec=load(folder/'spec.json')
        check(roll['protocol']==digest(folder/'spec.json') and spec['level']==level,'new draw')
        check({Path(k).name:v for k,v in spec['workers'].items()}==dict(binaries,**{'stream-qualification.py':digest(source)}),'probe identity')
        status=load(folder/'candidate.json')
        check(status==load(folder/'baseline.json') and status['exit']==0,'responses')
        for name in ('baseline','candidate'):
            check(not (folder/(name+'.stderr')).read_bytes(),'stderr')
        with (folder/'rows.csv').open() as f:
            rows=list(csv.DictReader(f))
        check(len(rows)==415,'draw coverage')
        for i,((kind,data),row) in enumerate(zip(draw.sample(roll['seed']),rows,strict=True)):
            check((str(i),kind,str(len(data)),hashlib.sha256(data).hexdigest())==tuple(row[k] for k in ('case','kind','length','input')),'generated input')
            check(row['before']==row['after'] and len(bytes.fromhex(row['after']))==32,'stream digest')
            check(all(row[k]=='True' for k in ('equal','valid_before','valid_after')),'recorded decoding')
    print(arm,'830 generated comparisons, work boundary',work[0])

def inventory(plan):
    out=[]
    for v in plan['visits']:
        spec=v['spec']
        keys=tuple((k,spec[k]) for k in ('protocol','name','input','prefix','expected','count'))
        roster=tuple((k,w['role']) for k,w in spec['workers'].items())
        out.append((v['session'],v['order'],v['leg'],v['index'],v['actors'],keys,roster))
    return out

def require_arm(root, name, expected):
    d=root/'equality'/name
    module=load(d/'module/manifest.json')
    source=[l.split()[0] for l in (d/'sources.sha').read_text().splitlines()]
    prior=load(root/'direct-lib/manifest.json')
    check(source==[module['compiler_sha256'],digest(d/'compiler.mcfg'),digest(d/'mechdeflate.mec'),prior['levels']['12']['inputs']['limits_sha256']],'trial sources')
    check(module['module']['sha256']==expected,'trial object digest')
    limits=[l.split()[0] for l in (d/'limit.sha').read_text().splitlines()]
    check(limits[1:5]==[expected,prior['levels']['6']['module']['sha256'],prior['archive_sha256'],digest(root/'variants/limit.c')],'limit build')
    check((d/'limit.log').read_text()=='stream verified\n','work limit test')
    for k in ('symbol','runtime_abi_sha256','work_policy'):
        check(module['module'][k]==prior['levels']['12']['module'][k],k)

def archive_panel(root,name,hashes,ref):
    base=name=='baseline'
    d=root/'equality'/name
    short=root/'cohort-direct' if base else d/'short'
    link=(root/'direct-v2' if base else d/'workers')/'binding.json'
    lib=(root/'direct-lib' if base else d/'combined')/'manifest.json'
    q=d/'file-results'
    check([digest(p) for p in (lib,short/'plan.json',q/'plan.json')]==hashes,'frozen package and schedules')
    m=load(lib)
    archive=m['archive_sha256']
    workers=load(link)
    plan=load(short/'plan.json')
    check(archive==workers['archive'] and digest(link)==plan['binding']['sha256'],'linked library')
    for role,value in plan['binding']['workers'].items():
        check(value==workers['artifacts'][role],'actor identity')
    check(inventory(plan)==inventory(load(root/'cohort-direct/plan.json')),'fixture or order changed')
    for level in ('6','12'):
        cmp=m['levels'][level]
        check(cmp['module']['sha256']==m['files_sha256'][cmp['object']],'object')
        check(cmp['inputs']['limits_sha256']==ref['levels'][level]['inputs']['limits_sha256'],'compile limits')
    check(m['levels']['6']['module']['sha256']==ref['levels']['6']['module']['sha256'],'level 6 change')
    if not base:
        check(m['levels']['12']['module']['sha256']==load(d/'module/manifest.json')['module']['sha256'],'first build')
        check(m['levels']['12']['inputs']['source_sha256']==digest(d/'mechdeflate.mec'),'solver source')
        check(m['levels']['12']['inputs']['config_sha256']==digest(d/'compiler.mcfg'),'build policy')
        require_arm(root,name,m['levels']['12']['module']['sha256'])
        safety(root,name,archive)
    subpanel.PLANS[short.name]=hashes[1]
    subpanel.replay(short)
    other=files(q,archive,hashes[2])
    basefile=load(root/'equality/baseline/file-results/plan.json')
    info=load(q/'plan.json')
    for key in ('inputs','oracle','schedule','timing'):
        check(info[key]==basefile[key],key)
    scores=tally(short,other)
    wins=sum(float(r['change_percent'])<0 for k,v in scores.items() if k!='x-ray' for r in v)
    print(name,wins,'of 30 on five fixtures. Full-file x-ray',sum(v['change_percent']<0 for v in other),'of 6.')
    return wins

def trials(root,name,hashes):
    d=root/'equality'/name
    check([digest(d/f) for f in ('protocol.json','visits.json','draw.json')]==hashes,'trial pins')
    spec=load(d/'protocol.json')
    names=spec['names']
    source=root/'equality/trial_panel.py'
    check(spec['runner']==digest(source) and spec['reader']==digest(Path(measure.__file__)),'runner')
    check(spec['rotations']==2*len(names) and spec['rounds']==20,'balanced design')
    oracle=root/'history/published-direct.csv'
    check(digest(oracle)==measure.ORACLE==spec['oracle'],'original expectations')
    with oracle.open() as f:
        expected={r['case']:r for r in csv.DictReader(f) if r['suite']=='fixtures' and r['level']=='12'}
    draw=load(d/'draw.json')
    check(draw['protocol']==hashes[0],'trial draw')
    trial=module(source)
    for arm in names:
        binary=spec['binaries'][arm]
        level=load(root/'equality'/arm/'module/manifest.json')
        require_arm(root,arm,binary['object'])
        check(level['module']['sha256']==binary['object']==binary['inputs'][-3],'trial object')
        check(binary['inputs'][-2:]==spec['binaries'][names[0]]['inputs'][-2:],'shared objects')
    visits=load(d/'visits.json')
    obs=load(d/'results.json')
    check(len(visits)==11*spec['rotations']*len(names)==len(obs),'trial coverage')
    keys=set(product(range(spec['rotations']),range(11),names))
    stream={}
    rng=random.Random(draw['seed'])
    shifted=[]
    for index in range(6):
        n=rng.randrange(6500,35500)
        cut=rng.randrange(n//3,2*n//3)
        raw=rng.randbytes(n)
        left=bytes(b%2**(3+index%4) for b in raw[:cut])
        right=bytes(b|128 for b in raw[cut:])
        data=(right+left) if index%2 else (left+right)
        shifted.append((f'shift-{index}',data,rng.randbytes(1+4*index),2*n+512))
    ordering=random.Random(draw['seed'])
    roster=names.copy()
    ordering.shuffle(roster)
    expected_visits=[]
    for r in range(spec['rotations']):
        selection=list(range(11))
        ordering.shuffle(selection)
        for i in selection:
            k=(i+r//2)%len(names)
            sequence=roster[k:]+roster[:k]
            if r%2:
                sequence.reverse()
            expected_visits.extend((r,i,a,(r+i)%4) for a in sequence)
    check(expected_visits==[(v['rotation'],v['case'],v['arm'],v['offset']) for v in visits],'visit order')
    known={v['spec']['name']:v['spec'] for v in load(root/'cohort-direct/plan.json')['visits']}
    for j,row in enumerate(visits):
        arm=row['arm']
        i=row['case']
        keys.remove((row['rotation'],i,arm))
        n=row['name']
        if i<5:
            check((row['input'],row['prefix'])==(known[n]['input'],known[n]['prefix']),'fixture inputs')
        else:
            label,b,p,cap=shifted[i-5]
            check((n,row['input'],row['prefix'],row['cap'])==(label,measure.blob(b),measure.blob(p),cap),'new inputs')
        raw=d/arm/(str(j)+'.raw')
        check(raw.with_suffix('.stderr').stat().st_size==0,'trial diagnostics')
        r=measure.check(raw,row,expected.get(n))
        check(obs[j]==r,'trial replay')
        hashes=tuple(r[k] for k in ('mech_sha','mech_bytes','c_sha','c_bytes'))
        check(stream.setdefault(n,hashes)==hashes,'stream changed')
    check(not keys and len(stream)==11,'balanced workload')
    print(name,len(obs),'balanced observations per-arm ratios against libdeflate, reused and fresh')
    trial.summary(obs,names)

def streams(root, name, archive):
    folder=root/'equality'/name/'streams'
    producer=load(folder/'binding.json')
    hashes={Path(key).name:value for key,value in producer['sha256'].items()}
    check(len(hashes)==len(producer['sha256']) and len(hashes['check'])==64,'unique stream worker')
    check(hashes['libmechdeflate.a']==archive,'stream library')
    for path in [root/'equality/streams.py',root/'equality/streams.c',Path(measure.__file__).with_name('matched.c')]:
        check(hashes[path.name]==digest(path),'stream worker source')
    path=root/'history/published-direct.csv'
    check(digest(path)==measure.ORACLE==hashes[path.name],'stream expectations')
    with path.open() as f:
        rows=list(csv.DictReader(f))
    expected={(int(r['level']),r['suite'],r['case']):r for r in rows}
    check(len(expected)==len(rows)==186,'expectation count')
    inputs={}
    expected_files={'binding.json',*(str(i)+'.json' for i in range(186))}
    for artifact in ('check','link.map'):
        if (folder/artifact).exists():
            check(digest(folder/artifact)==hashes[artifact],'local artifact')
            expected_files.add(artifact)
    check({p.name for p in folder.iterdir()}==expected_files,'stream files')
    for i in range(186):
        r=load(folder/(str(i)+'.json'))
        key=r['level'],r['suite'],r['case']
        match=expected.pop(key)
        digests=(r['source'],r['prefix'])
        check(all(len(v)==64 for v in digests) and inputs.setdefault(key[1:],digests)==digests,'stream input')
        check(r['code']==0 and not r['stderr'],'stream exit')
        lines=r['raw'].splitlines()
        check(len(lines)==2,'fresh stream pair')
        for label,line in zip(('mech','c'),lines,strict=True):
            check(line.split()==[match[label+'_sha'],*digests,match[label+'_bytes']],'stream hash and length')
    check(not expected and len(inputs)==93,'stream coverage')
    print(name,'186 published output pairs replayed')


def main(root):
    pins=load(Path(__file__).with_name('inventory.json'))
    ref=load(root/'direct-lib/manifest.json')
    for name,hashes in pins['archives'].items():
        archive_panel(root,name,hashes,ref)
    for name,pin in pins['stream_pairs'].items():
        check(name in pins['archives'],'stream package')
        d=root/'equality'/name
        check(digest(d/'streams/binding.json')==pin,'stream inventory')
        streams(root,name,load(d/'combined/manifest.json')['archive_sha256'])
    for name,hashes in pins['trials'].items():
        trials(root,name,hashes)

if __name__=='__main__':
    main(Path(sys.argv[1]))
