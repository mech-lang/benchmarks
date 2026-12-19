"""Build a review copy. Leave the official M1 results and repositories intact."""
from pathlib import Path
import csv,gzip,hashlib,json,os,shutil,sys,tarfile,subprocess
from collections import Counter

base=Path.cwd()
work=Path(os.environ["WORK"])
review=base/"evidence/qualification-04"
r=base/"receipts-04"
bench=Path(os.environ["B"])
mech=Path(os.environ["M"])
brief=Path(os.environ["BRIEF"])
frozen=bench/os.environ["QPATH"]/"integrity-1217"
extras=Path(os.environ["JOB"])/"variants"

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def put(name,p):
    if name in files or not p.is_file() or p.is_symlink(): raise ValueError(p)
    files[name]=p

def pick(p):
    parts=p.parts
    root=parts[0]
    if set(parts)&{'__pycache__','link-target','unit-target'}:return False
    if root in {'known','pilot','details','known-report','known-account','formal-account'}:return True
    if root in {'results','extra','probe-confirmation','B','public','relocated'}:
        if root=='results' and len(parts)>1:
            if parts[1] in {'level6-full','level12-full','level6-smoke','level12-smoke','batch-equivalence'}:return True
            if parts[1] in {'concurrent','F'}:return False
        if root=='public' and len(parts)>1 and parts[1] in {'warmed-6','warmed-12'}:return True
        if root=='public' and len(parts)>1 and parts[1] in {'oracle','reference'}:return False
        if root=='relocated' and ('profiles' in parts or 'licenses' in parts):return False
        if p.suffix in {'.csv','.json','.jsonl','.log','.stdout','.stderr','.map','.exit','.command','.time','.sha','.sha256','.revision'}:return True
        if p.name.endswith('link-map.txt'):return True
        return p.name in {'status','stderr','stdout','time','compiler.txt','command.txt','boundary-command.txt','began'}
    return len(parts)==1 and p.name in {'archive.sha256','freeze.json','tamper-original.json','first-verdict.json'}

files={}
for dr in ['results','known','pilot','details','B','public','formal-account','known-account','known-report','extra','probe-confirmation','relocated']:
    if not (work/dr).is_dir():continue
    for p in (work/dr).rglob("*"):
        if p.is_file() and pick(p.relative_to(work)):
            if p.is_symlink() and p.parent.name=="archive-fixture":
                target = work/"results/public-drivers"/{"mech-worker":"fixture-worker","metadata.json":"level12-binding.json"}[p.name]
                if p.resolve(strict=True)!=target:raise ValueError(p)
                continue
            put(str(p.relative_to(work)),p)
for p in work.iterdir():
    if p.is_file() and pick(p.relative_to(work)):put(p.name,p)
for p in r.rglob("*"):
    if p.is_file():put(str(p.relative_to(base)),p)
for name,root in (("A",Path(os.environ['A_WORKER'])),("R",Path(os.environ['R_WORKER']))):
    for file in ("identity.json","link.log","link.map"):
        put(name+"/"+file,root/file)
for name in ('limit.c','consumer-with-return.h'):put('resource-check/'+name,extras/name)
put("resource-check/resources",base/"changes/pilot/resources")
for g in ['config-04','config-04-before','run-04','qualification-ledger.py','ready','load-*04.log','plans04.sha256',
          'check-receipts04','*receipt04.log','paired-progress.py','qual-details.py','qual-checkpoint.py',
          'prechecks04','build04','observe-04','signoff04','plans04','extra04','first-plan04.sha256',
          'finish-evidence04.py','phase-results04.py']:
    for p in (base/"audit").glob(g):put("audit/"+p.name,p)
for p in ('inputs.py','draws.json','comparisons.csv','history/matched-fixtures.csv','history/extended.csv'):
    # Only commit checksums of the supplied material. Replay requires the independent brief.
    if not (brief/p).is_file():raise ValueError(p)
put('previous/ledger.csv',base/'evidence/qualification/ledger.csv')
put('changes-from-03.csv',work/'changes-from-03.csv')
sizes=Counter()
for key,p in files.items():sizes[Path(key).parts[0]]+=p.stat().st_size
print(len(files),[(s,round(n/2**20,2)) for s,n in sizes.most_common()])
if sys.argv[1:]!=['--pack']:sys.exit()
review.mkdir()
for folder in sorted(r.iterdir()):
    if folder.is_dir():subprocess.run(['shasum','-a','256','--quiet','-c','control.sha256'],cwd=folder,check=True)
for var,rel in [('FREEZE_SHA','freeze.json'),('KNOWN_SHA','known/matched/plan.json'),('PUBLIC_SHA','public/plan.json'),
                ('PUBLIC_EVIDENCE_SHA','public/evidence.json')]:
    if sha(work/rel)!=os.environ[var]:raise ValueError(rel)
for rel in ['first-verdict.json','tamper-original.json']:
    if sha(work/rel)!=sha(work/"results/verdict.json"):raise ValueError(rel)
for src,dst in [('replay-qualification04.py','replay.py'),('qualification-ledger.py','qualification-ledger.py'),('pack-qual04.py','pack.py'),('qual-details.py','qual-details.py')]:
    shutil.copyfile(base/'audit'/src,review/dst)
shutil.copyfile(base/'audit/finish-evidence04.py',review/'finish-evidence.py')
shutil.copyfile(base/'audit/phase-results04.py',review/'phase-results04.py')
shutil.copyfile(base/'audit/reconcile04.py',review/'reconcile04.py')
with (review/'files.csv').open("x",newline="") as ledger:
    w=csv.writer(ledger,lineterminator="\n")
    w.writerow(['file','bytes','sha256'])
    pending=iter(sorted(files.items()))
    k=0
    more=True
    while more:
        path=review/f"raw-{k:04}.tar.gz"
        with path.open('xb') as dest,gzip.GzipFile(filename='',mode='wb',fileobj=dest,compresslevel=4,mtime=0) as z,tarfile.open(fileobj=z,mode='w|') as arc:
            for name,p in pending:
                n=p.stat().st_size
                w.writerow([name,n,sha(p)])
                info=tarfile.TarInfo(name)
                info.size=n
                info.mode=0o600
                with p.open("rb") as f:arc.addfile(info,f)
                if dest.tell()>20_000_000:break
            else:more=False
        k+=1
        print(path.name,path.stat().st_size,flush=True)
        if path.stat().st_size>=48*2**20:raise ValueError(path)
