"""Replay the original, asymmetric public comparison without changing its timers."""
import argparse, csv, gzip, hashlib, json, math, os, shutil, statistics, subprocess, sys, tarfile
from itertools import permutations
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'records'))
from record_io import need, same, read, sha, canonical, load, table, unique
from scores import scores

PUBLISHED='c4d57e7ee623b68081fa1ab8f80e383577f6df03bb5d5344ad57fc82ffa2b3e2'
REFERENCE='af328169fa9ede9fa22b7942eedf2c8db297627606254c6eb2c871c417b87c85'
PEER={'encoder.o':'fd35728446cd309af78c9334d8af6539810f099b8e764bc769b852980441f726',
      'libdeflate-alloc.o':'d54cc202e299bcd92c533638846c979348dc9a5b947c95f150d31434e9ba232d',
      'libdeflate-arm.o':'1294dffb8fc3dcde0298edcb15c2314e630c17cdb9f7f1b7de1790cb27aaa7ad'}
PIN='58aacf08a0005d18895c5a5e5efde2f1ec29949696b2342a3af07a49357584fe'

def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def extract(base,target,pin):
    path,=base.glob('*.tar.gz')
    same(digest(path),{PUBLISHED:'9a0d07f41d28f1fd878ca0eb02dac2823cae79cce8e0c81b67d3ebd97920bf5e',
        REFERENCE:'50074a882f6bd8be71577b9adfeaffffde4c2c8334016136a75f3b47e2bb0274'}[pin],'archive tarball')
    target.mkdir()
    with tarfile.open(path) as archive:
        for name in ['lib/libmechdeflate.a','include/mechdeflate.h','build/program.o','levels/6/program.o']:
            member=archive.getmember('mechdeflate/'+name)
            need(member.isfile(),'expected regular archived file')
            dest=target/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            with archive.extractfile(member) as source, dest.open('xb') as out:shutil.copyfileobj(source,out)
    same(digest(target/'lib/libmechdeflate.a'),pin,'unpacked library')

def bind(out,cmd,tag):
    with (out/(tag+'.log')).open('xb') as log:
        log.write((canonical(list(map(str,cmd)))+'\n').encode())
        log.flush()
        subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True)

def pinset(dest,paths):
    need(len(paths)>0 and len(paths)==len(set(paths)),'inventory')
    dest.write_text(canonical({str(p):digest(p) for p in paths})+'\n')
    return digest(dest)

def check(path,pin):
    for filename,h in load(path,pin).items():
        same(digest(Path(filename)),h,filename)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['plan','collect','verify','historical'])
    for name in ['qualification','reference_stage','out']:parser.add_argument(name,type=Path)
    parser.add_argument('--package',type=Path)
    parser.add_argument('--archive',default=PUBLISHED)
    parser.add_argument('--pin')
    parser.add_argument('--evidence')
    args=parser.parse_args()
    need(sys.flags.optimize==0 and 'PYTHONOPTIMIZE' not in os.environ,'original drivers need assertions')
    os.environ['LC_ALL']='C'
    q,stage,out=[x.resolve() for x in (args.qualification,args.reference_stage,args.out)]
    groups=q/'compact-prepared-match-groups'
    public=groups/'prefetch-and-four-record-tally-m1'
    old=groups/'diagnosis/standard-shared-literal-archive-m1'
    replay=groups/'replay'
    drivers=q.parent/'public-drivers'
    six=q.parents[3]/'level6-m1/fixture-parity/measure.py'
    st6=stage/'level6'
    st12=stage/'level12-fixture-stage'
    peer=st6/'inputs/reference'
    records=table(HERE.parent/'records/published.csv',PIN)
    if args.action=='historical':
        return print(canonical(scores(public,records,True)))
    pkg=args.package.resolve() if args.package else out/'published'
    control=out/'reference'
    one=out/'one'
    workers=out/'candidate'
    reference=out/'archive'
    binding=out/'candidate-binding.json'
    fixture=st6/'fixtures.json'
    archive=pkg/'lib/libmechdeflate.a'
    plan=out/'plan.json'
    recipe=out/'identities.json'
    inputs=out/'oracle/level6-full'
    py=[sys.executable,'-B']
    runs=[[*py,replay/'quick-cpu.py',inputs.parent,stage,one,out/f'direct-{level}.json',str(level),'fixtures','silesia'] for level in (6,12)]
    runs += [[*py,six,fixture,out/'warmed-6','--cycles','1','--actor','archive='+str(reference/'level6-actor'),
              '--actor','candidate='+str(workers/'level6-actor'),'--actor','libdeflate='+str(st6/'inputs/actors/libdeflate')],
             [*py,public/'measure-packages.py',st12,reference/'level12-binding.json',binding,out/'warmed-12']]
    execution=dict(commands=[list(map(str,x)) for x in runs],archive=args.archive,control=REFERENCE,
                   policy='original public actor lifetimes, direct, then warmed, one attempt')
    if args.action=='plan':
        out.mkdir()
        extract(old,control,REFERENCE)
        if not args.package:extract(public,pkg,PUBLISHED)
        same(digest(archive),args.archive,'candidate')
        inputs.mkdir(parents=True)
        shutil.copyfile(st6/'verified.json',inputs/'verified.json')
        (inputs/'empty-prefix').touch()
        for p,h,d in [(control,REFERENCE,reference),(pkg,args.archive,workers)]:
            bind(out,['bash',drivers/'link.sh',p,h,d],'link-'+d.name)
        obj=pkg/'build/program.o'
        b=load(workers/'level12-binding.json')
        b.update(replacement_object={'path':str(obj),'sha256':digest(obj)})
        binding.write_text(canonical(b)+'\n')
        for name,h in PEER.items():same(digest(peer/name),h,name)
        bind(out,['cc','-std=c11','-O2','-Wall','-Wextra','-Werror','-I'+str(drivers),'-I'+str(pkg/'include'),
                  replay/'one-cpu.c',workers/'fixture-public-abi.o',*[peer/k for k in PEER],archive,'-liconv','-lresolv',
                  '-Wl,-map,'+str(out/'one.map'),'-o',one],'direct-build')
        c=load(st12/'pinned-peers/pins.json')['actors']['libdeflate']
        same(digest(Path(c['command'][0])),'06e3b4b11fafb5a79ee4a44a0462682662e72f3520b94fd8dd34b6f5e9c2e1d2','level12 C')
        same(digest(st6/'inputs/actors/libdeflate'),'78ccba55bb270d35faf6364495ef047e12d172c68727da918114e7d3c1b98da8','level6 C')
        fixed=[one,archive,control/'lib/libmechdeflate.a',control/'build/program.o',obj,pkg/'levels/6/program.o',
               pkg/'include/mechdeflate.h',out/'one.map',binding,drivers/'link.sh',replay/'quick-cpu.py',replay/'one-cpu.c',
               six,public/'measure-packages.py',inputs/'verified.json',inputs/'empty-prefix',st6/'inputs/actors/libdeflate',
               Path(c['command'][0]),st12/'pinned-peers/pins.json',st12/'pinned-peers/libdeflate-output-oracle.json',
               stage/'level12-reference.json',stage/'silesia/corpus.json',fixture,st12/'fixtures.json',*[peer/k for k in PEER],
               *HERE.glob('*.py'),HERE.parent/'records/record_io.py']
        for d in [reference,workers]:fixed.extend(x for x in d.iterdir() if x.is_file())
        execution['files']=pinset(recipe,fixed)
        plan.write_text(canonical(execution)+'\n')
        print(digest(plan))
        return
    need(args.pin,'supply pre-collection plan digest')
    execution['files']=digest(recipe)
    same(load(plan,args.pin),execution,'archived commands and hashes')
    check(recipe,execution['files'])
    same(digest(archive),args.archive,'requested archive')
    for n,d,h in [(6,fixture,'a95e8dab5f89a2b051e67baee2ddbb23bdbfd82a3e1d619dda0b6d4f328cf106'),
                  (12,st12/'fixtures.json','18ff24c49151e6e4d98342201c3656ad0154ce0e09d35a542d929791faff0989')]:
        sources={r['case']:r for r in records if r['level']==str(n) and r['group']=='fixtures'}
        cases=load(d,h)
        same(len(cases),81,'fixtures')
        for case in cases:
            row=sources.pop(case['name'])
            for k,label in [('input','source'),('prefix','prefix')]:
                same(digest(Path(case[k])),row[label],k)
                same(case[k+'_bytes'],int(row[k+'_bytes']),k)
            same(case['capacity'],int(row['capacity']),'capacity')
            if n==12:same(digest(Path(case['expected'])),case['expected_sha256'],'expected')
        need(not sources,'fixture coverage')
    for row in records:
        if row['group']=='silesia' and row['level']=='6':
            same(digest(stage/'silesia'/row['case']),row['source'],'direct Silesia')
    evidence=out/'evidence.json'
    if args.action=='collect':
        (out/'began').touch(exist_ok=False)
        for i,cmd in enumerate(runs):
            bind(out,cmd,'run-'+str(i))
            same(digest(archive),args.archive,'archive drift')
        print(pinset(evidence,[p for p in out.rglob('*') if p.is_file() and p!=evidence and
                               (p.parent.name.startswith('warmed-') or p.name.startswith(('direct-','run-')))]))
    else:
        need(args.evidence,'supply independent evidence digest')
        check(evidence,args.evidence)
    check(recipe,execution['files'])
    result=scores(out,records,False)
    print(canonical(dict(plan=args.pin,measurements=digest(evidence),archive=args.archive,**{str(level): row for level,row in result.items()})))

if __name__=='__main__':main()
