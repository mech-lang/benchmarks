"""Offline re-audit of execution records using the pinned comparison tools and expected outputs."""
from pathlib import Path
import csv,hashlib,json,random,sys,subprocess,tarfile
from collections import defaultdict
from statistics import median
from io import StringIO

ROOT=Path(__file__).resolve().parent
REV="358964e12fb154b75bcf5fa92ab273cdb0eeca4f"

def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def need(ok,reason):
    if not ok:raise ValueError(reason)

def unpack(pin, dst):
    check=ROOT/'SHA256SUMS'
    need(digest(check)==pin,'packet pin')
    names=set()
    for line in check.read_text().splitlines():
        h,k=line.split('  ',1)
        need(Path(k).name==k and k not in names and (ROOT/k).resolve()==ROOT/k and digest(ROOT/k)==h,k)
        names.add(k)
    need(names=={p.name for p in ROOT.iterdir() if p!=check},'packet inventory')
    rows=list(csv.DictReader((ROOT/'files.csv').open()))
    expected={r['path']:r for r in rows}
    need(len(rows)==len(expected)>0,'duplicate records')
    dst.mkdir()
    for packet in ('links','records'):
        with tarfile.open(ROOT/(packet+'.tar.gz'),'r:gz') as src:
            for t in src:
                row=expected.pop(t.name)
                path=dst/t.name
                need(path.resolve().is_relative_to(dst) and t.isfile() and t.size==int(row['bytes']),t.name)
                path.parent.mkdir(parents=True,exist_ok=True)
                with path.open('xb') as f:
                    f.write(src.extractfile(t).read())
                need(digest(path)==row['sha256'],t.name)
    need(not expected,'incomplete extraction')

def focus(folder,expected,first,second,title,seed):
    from protocol import replay,load,same
    from report import POLICIES
    scores=defaultdict(list)
    for j in range(16):
        reverse=j%4 in (1,2)
        arm1,arm2=(second,first) if reverse else (first,second)
        name=f'{title}-{j:02}'
        block=folder/f'block-{j:02}'
        pin=(folder/(name+'.pin')).read_text().strip()
        p=load(block/'plan.json',pin)
        same((p['workers'],p['seed'],p['dataset'],p['cold']),({'A':arm1,'B':arm2},seed+j,name,False),'control')
        observations,_=replay(block,pin,expected)
        for i,m in enumerate(expected):
            for policy,(mech,c) in POLICIES.items():
                for order in ['all','mech-first','c-first']:
                    def value(visits,slot):
                        return median(d[slot][1] for v in visits for d in observations[v][i]
                                if order=='all' or (d[mech][0]<d[c][0])==(order=='mech-first'))
                    left,right=([1,2],[0,3]) if reverse else ([0,3],[1,2])
                    a,b=value(left,mech),value(right,mech)
                    ca,cb=value(left,c),value(right,c)
                    scores[m['case'],policy,order].append([a,b,ca,cb,b/a,cb/ca,a/ca,b/cb])
    rng=random.Random(20261226 if title=='identical' else 20261225)
    draw=[rng.choices(range(16),k=16) for _ in range(5000)]
    rows=list(csv.reader((folder/'results.csv').open()))
    same(len(scores),84,'complete subset')
    same(len(rows),85,'summary rows')
    for (key,records),row in zip(scores.items(),rows[1:],strict=True):
        same(len(records),16,'all blocks')
        cols=list(zip(*records))
        def bounds(i):
            values=sorted(median([cols[i][k] for k in indices])for indices in draw)
            return [values[124],values[4874]]
        answer=[*key,*map(median,cols),*bounds(4),*bounds(7),sum(x<1 for x in cols[4])]
        same(row,list(map(str,answer)),key)

def gate(src,artifacts):
    from support import module,DRIVERS,read,same
    from campaigns import silesia_leg
    from batch_v2 import verify
    from campaign_stats import balanced_cycles,paired_log
    from panels.diagnose import ISSUES,TINY
    code=module(DRIVERS/'qualify-level12.py')
    root=src/'gate-results'
    sheet=read(root/'short/plan.json')
    full=read(root/'file-results/plan.json')
    arm=src.name
    same(full['archive'],artifacts['round4/'+arm+'/archive/lib/libmechdeflate.a'],'archive')
    same(full['workers']['archive']['sha256'],artifacts['round4/'+arm+'/gate-results/file-worker'],'worker')
    same(full['map_digest'],digest(root/'file-worker.map'),'worker map')
    receipt=root/'workers/binding.json'
    linked=read(receipt)
    same(full['archive'],linked['archive'],'same archive')
    slots={r:artifacts[f'round4/{arm}/gate-results/workers/{r}'] for r in ['archive','F','roc','libdeflate']}
    same(sheet['binding'],dict(protocol=linked['protocol'],sha256=digest(receipt),workers=slots),'short binding')
    for r,h in linked['artifacts'].items():
        k=f'round4/{arm}/gate-results/workers/{r}'
        same(artifacts[k] if k in artifacts else digest(root/'workers'/r),h,k)
    pairs=defaultdict(list)
    same(len(sheet['visits']),96,'visits')
    for v in sheet['visits']:
        spec=v['spec'];name=spec['name']
        folder=root/'short'/v['session']/(v['order']+'-'+v['leg'])/name
        blocks=verify.replay(folder,spec,tuple(v['actors']),v['index'],balanced_cycles)
        slots={role:k for k,role in v['roles'].items()}
        ns={role:median(b['means'][k]for b in blocks)*1e9 for role,k in slots.items()}
        pairs[v['session'],v['order'],name].append(code['score'](blocks,'means',slots,paired_log,ns))
    wanted={(f'session-{i}',o,k)for i in (1,2,3) for o in ('forward','reverse') for k in ISSUES|TINY}
    same(set(pairs),wanted,'diagnostic inventory')
    outcomes=list(csv.DictReader((root/'short/crossed.csv').open()))
    same(len(outcomes),48,'all crossed cells')
    metric='archive/libdeflate'
    for r in outcomes:
        key=r['session'],r['order'],r['case']
        both=pairs.pop(key)
        same(len(both),2,'two legs')
        score=code['combine']([{key[2]:v} for v in both])[key[2]]
        same(float(r['change_percent']),score['change_percent'][metric],'crossed ratio')
        same(int(r['leg_misses']),sum(x['logs'][metric]>=0 for x in both),'misses')
    files={}
    for session,visits in full['schedule'].items():
        by_order=defaultdict(list)
        for visit in visits:
            order=visit['order']
            slots={k:'F' if v=='previous' else 'archive' for k,v in visit['slots'].items()}
            folder=root/'file-results'/session/(order+'-'+visit['leg'])
            by_order[order].append(silesia_leg(folder,order,slots,full['workers'],full['inputs'],full['oracle'],code,paired_log,False))
        for order,both in by_order.items():
            same(len(both),2,'file legs')
            score=code['combine'](both)['x-ray']
            files[session,order]=score['change_percent'][metric],sum(x['x-ray']['logs'][metric]>=0 for x in both)
    raw=read(root/'file-results/scores.json')
    same((len(raw),len(files)),(6,6),'x-ray count')
    for v in raw:
        same(files.pop((v['session'],v['order'])),(v['change_percent'],v['leg_misses']),'x-ray')
    print(arm,'paired checks, 30 selected fixtures, 18 clock controls, 6 x-ray',flush=True)

def main():
    need(sys.version_info[:2]==(3,14) and __debug__,'Python 3.14, assertions enabled')
    pin,tool,brief,stage,dest=sys.argv[1:]
    tool,brief,stage,dest=map(lambda p: Path(p).resolve(),(tool,brief,stage,dest))
    def git(*args):
        return subprocess.check_output(['git','-C',tool,*args],text=True).strip()
    need(git('rev-parse','HEAD')==REV and not git('status','--porcelain'),'tool checkout')
    unpack(pin,dest)
    sys.path[:0]=[str(tool/'matched'),str(tool.parent/'release-closeout'),str(dest/'round4/span')]
    from protocol import same,load,canonical,sha
    from known import check_offline
    from build import PINS
    from report import report
    from data import samples,CONTROL
    artifacts={r['path']:r['sha256'] for r in csv.DictReader((ROOT/'artifacts.csv').open())}
    def inputs():return samples(brief,stage)
    cases=[m for m,s,p in inputs()]
    same(len(cases),273,'cases')
    focus_cases=[m for m in cases if m['study']=='fixtures' and 4096<=m['input_bytes']<=16384]
    same(len(focus_cases),14,'range')
    def identity(name,pin,level6):
        path=dest/'trials'/(name+'-link')
        r=load(path/'identity.json',pin)
        same(digest(path/'link.map'),r['map'],'link')
        same(r['worker'],artifacts['trials/'+name+'-link/paired'],'worker')
        files=r['inputs']
        for n,h in dict(PINS,**{'paired.c':digest(tool/'matched/paired.c')}).items():
            same([v for k,v in files.items() if Path(k).name==n],[h],n)
        objc=['26c3a4bd71243186d490042176f49f53435c34dc0d675d523a1da74bde3c0ae6',level6,
              'a5d9dda258e612c25f928f8dd50b3fb2c963de08633d1fa91065630cb049e1ab',
              '8b5f4b61a1599e92d7e38421ca08ed457f765d882c80da5cf07811903c623e4b']
        need(all(v in files.values() for v in objc),'components')
        same(r['archive'],sha(canonical(objc).encode()),'link identities')
        return dict(archive=r['archive'],identity=pin,digest=r['worker'],size=r['size'])
    old=identity('after-base',CONTROL,'3c4e3a182680599a150c6db7d10c95d489354331973afee0976cef8c92bd38b0')
    current=identity('extent','37533e6e1a5271e03931acbee556368196e4cb28f8e7eb5efdf1ffe81e957dfb',
         'd701608f58306fb0d1913d06d073b0dddeb25fc0331081f1d1b3ac2dcd4f4386')
    for name in ('span','cold'):
        src=dest/'round4'/name
        key='round4/'+name+'/changed/'
        same(artifacts[key+'source.o'],artifacts[key+'decoded.o'],'level 6')
        same(artifacts[key+'twelve.o'],artifacts[key+'twelve-decoded.o'],'level 12')
        same(artifacts[key+'twelve.o'],'26c3a4bd71243186d490042176f49f53435c34dc0d675d523a1da74bde3c0ae6','level 12 unchanged')
        worker=identity(name,(src/'worker.pin').read_text().strip(),artifacts[key+'source.o'])
        gate(src,artifacts)
        for k,w in [('A',current),('B',worker)]:
            for when in ('before','after'):
                check_offline(src/(when+'-'+k),w,inputs,('mech','c'),False)
        for k,tag in enumerate(['first','second']):
            folder=src/tag
            pin=(src/(tag+'.pin')).read_text().strip()
            plan=load(folder/'plan.json',pin)
            prefix,seed=('byte-limit-',20261223) if name=='span' else ('fallback-',20261227)
            same([plan['workers'],plan['seed'],plan['cold'],plan['dataset']],[{'A':current,'B':worker},seed+k,False,prefix+tag],'plan')
            out=src/(tag+'-check')
            same(len(report(folder,pin,cases,out)),546,'cases')
            for f in ('cases.csv','summary.csv'):
                same(digest(out/f),digest(src/(tag+'-report')/f),'table')
            same(digest(out/'cases.csv'),digest(ROOT/(name+'-'+tag+'.csv')),'published table')
        base=2026121800 if name=='span' else 2026122000
        focused=[('rotate',current,worker,'balanced',base),('identical',current,current,'identical',base+100)]
        if name=='cold':
            focused.extend([('combined',old,worker,'combined',2026122300),('history',old,current,'history',2026122200)])
        for kind,a,b,title,seed in focused:
            focus(src/kind,focus_cases,a,b,title,seed)
            same(digest(src/kind/'results.csv'),digest(ROOT/(name+'-'+kind+'.csv')),'published focused table')
        print(name,'273 streams, 2 full crossovers,',len(focused)*16,'focused blocks replayed',flush=True)
    print('Development checks only. The separate release verdict governs qualification.')
if __name__=='__main__':main()
