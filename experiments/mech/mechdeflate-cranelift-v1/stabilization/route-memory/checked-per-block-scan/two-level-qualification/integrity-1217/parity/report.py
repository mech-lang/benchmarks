"""One accounting row per comparison, including individual leg losses."""
import csv, json, sys
from statistics import median
from pathlib import Path
from collections import defaultdict

def read(f):
    return json.loads(f.read_bytes())

def write(f,rows):
    with f.open('w',newline='') as out:
        w=csv.DictWriter(out,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def build(root,dest):
    inventory=read(Path(__file__).with_name('inventory.json'))
    obs=[]
    identity=[]
    for name in inventory['archives']:
        work=root/'equality'/name
        short=root/'cohort-direct' if name=='baseline' else work/'short'
        lib=read((root/'direct-lib' if name=='baseline' else work/'combined')/'manifest.json')
        binding=read((root/'direct-v2' if name=='baseline' else work/'workers')/'binding.json')
        values={'compiler':lib['compiler_sha256'],'archive':lib['archive_sha256']}
        if name!='baseline':
            values['compiler-single-level-stage']=read(work/'module/manifest.json')['compiler_sha256']
        for level,info in lib['levels'].items():
            values['object-'+level]=info['module']['sha256']
        for entry,value in binding['artifacts'].items():
            if '.' not in entry:
                values['fixture-worker-'+entry]=value
        for key,info in read(work/'file-results/plan.json')['workers'].items():
            values['file-worker-'+key]=info['sha256']
        if name in inventory['stream_pairs']:
            manifest=read(work/'streams/binding.json')
            values['stream-worker']=next(v for k,v in manifest['sha256'].items() if Path(k).name=='check')
        for k,v in values.items():
            if len(v)!=64 or len(bytes.fromhex(v))!=32:
                raise ValueError('Invalid digest for '+k)
            identity.append(dict(build=name,artifact=k,sha256=v))
        with (short/'crossed.csv').open() as src:
            rows=list(csv.DictReader(src))
        for r in rows+read(work/'file-results/scores.json'):
            n=r['case']
            part='control' if n in ('empty','one-stored','seven-stored-prefix') else ('file' if n=='x-ray' else 'fixture')
            obs.append(dict(build=name,subset=part,case=n,session=r['session'],order=r['order'],
                            change_percent=r['change_percent'],leg_misses=r['leg_misses'],
                            below_parity=int(float(r['change_percent'])<0)))
    write(dest/'scores.csv',obs)
    write(dest/'exceptions.csv',[v for v in obs if not v['below_parity'] or int(v['leg_misses'])>0])
    matched=[]
    for trial in inventory['trials']:
        t=root/'equality'/trial
        spec=read(t/'protocol.json')
        rows=read(t/'results.json')
        index={(r['name'],r['arm'],r['rotation']):r for r in rows}
        reference=spec['names'][0]
        for n in sorted(set(r['name'] for r in rows)):
            for mode in ['reuse','fresh']:
                for arm in spec['names']:
                    take=[index[n,arm,i] for i in range(spec['rotations'])]
                    baseline=[index[n,reference,i] for i in range(spec['rotations'])]
                    effect=median(a['mech_'+mode]/b['mech_'+mode] for a,b in zip(take,baseline,strict=True))
                    matched.append(dict(trial=trial,case=n,lifetime=mode,build=arm,reference=reference,
                       rotation_count=len(take),median_mech_vs_control=effect,
                       median_mech_vs_libdeflate=median(a[mode] for a in take),
                       mech_first_vs_libdeflate=median(a[mode+'_mech_first'] for a in take),
                       c_first_vs_libdeflate=median(a[mode+'_c_first'] for a in take)))
    write(dest/'matched.csv',matched)
    write(dest/'artifacts.csv',identity)
    grouped=defaultdict(list)
    for v in obs:
        grouped[v['build'],v['subset'],'crossed','worker'].append((float(v['change_percent']),int(v['leg_misses'])))
    for v in matched:
        split=(v['mech_first_vs_libdeflate']<1)!=(v['c_first_vs_libdeflate']<1)
        group='draw' if v['case'].startswith('shift-') else 'fixture'
        grouped[v['build'],group,v['trial'],v['lifetime']].append((v['median_mech_vs_libdeflate']-1,split))
    table=[]
    for (build,subset,trial,mode),results in grouped.items():
        expected={'fixture':30,'file':6,'control':18}[subset] if trial=='crossed' else {'fixture':5,'draw':6}[subset]
        wins=sum(value<0 for value,_ in results)
        losses=sum(value>0 for value,_ in results)
        ties=sum(value==0 for value,_ in results)
        if wins+losses+ties!=expected:
            raise ValueError('Incomplete or nonfinite comparisons')
        exceptions=sum(n for _,n in results)
        table.append(dict(build=build,trial=trial,subset=subset,lifetime=mode,
                     wins=wins,ties=ties,losses=losses,missing=expected-len(results),
                     leg_misses=exceptions if trial=='crossed' else '',
                     split_orders=exceptions if trial!='crossed' else ''))
    write(dest/'counts.csv',table)
if __name__=='__main__':
    build(Path(sys.argv[1]),Path(sys.argv[2]))
