"""Collect the two runs from the original local layout without shipping binaries."""
import csv,gzip,hashlib,shutil,subprocess,sys,os
from pathlib import Path
root=Path("evidence/extent")
root.mkdir()
sys.path.insert(0,str(Path(os.environ["NB"])/"integrity-1217/finish"))
from lines import count
omitted=[]
def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def include(src,rel):
    dest=root/rel
    dest.parent.mkdir(exist_ok=True,parents=True)
    if src.is_symlink() or dest.exists():
        raise ValueError(str(src))
    if src.name in ('observe','emit','A-diagnostic','B-diagnostic','consumer','limit','paired') or src.suffix in ('.rlib','.rmeta','.o','.d'):
        omitted.append([str(rel),src.stat().st_size,sha(src)])
    elif src.name=='link.map':
        with src.open('rb') as f,gzip.GzipFile(str(dest)+".gz",mode="xb",mtime=0) as g:
            shutil.copyfileobj(f,g)
    else:
        shutil.copyfile(src,dest)
        if sha(src)!=sha(dest):raise ValueError(str(src))
for src,rel in [(Path('next-scan'),Path('runs')),(Path('trials/after-base-link'),Path('components/A')),(Path('trials/extent-link'),Path('components/B'))]:
    for p in sorted(src.rglob('*')):
        if p.is_file():include(p,rel/p.relative_to(src))
with (root/'artifacts.csv').open('x') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['path','bytes','sha256'])
    w.writerows(omitted)
for name in ['load-extent03.log','packet-replay1.out','follow-replay1.out','checksum-folder.py','package-extent.py']:
    include(Path('audit')/name,Path('receipts')/name)
include(Path('evidence/followup/runs/control-report/cases.csv'),Path('runs/control.csv'))
include(Path('evidence/followup/runs/diagnosis/first-access.csv'),Path('runs/first-access.csv'))
include(Path('followup/component-link.py'),Path('recipe/component-link.py'))
include(Path('audit/extent-replay.py'),Path('replay.py'))
include(Path('audit/extent-summary.py'),Path('summarize.py'))
subprocess.run([sys.executable,'-B',root/'summarize.py',root/'runs',root/'review'],check=True)
# Count programs added by this review separately from source changes in Mech.
with (root/'loc.csv').open('x') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['type','path','nonblank','noncomment'])
    for p in sorted(root.rglob('*')):
        if p.is_file() and (p.suffix in ('.py','.rs','.c') or p.name in ('emit-both','setup')):
            kind='development or replay'
            if p.name=='original.rs' or p.parent.name in ('base1','recipe') or p.name=='checksum-folder.py':
                kind='reference or earlier snapshot'
            w.writerow([kind,p.relative_to(root),*count(p.read_text(),p.suffix)])
    repo=Path(os.environ['MB'])
    path='hosts/gpu/src/native_artifact/program/compact/prepared_matches.rs'
    prev=subprocess.check_output(['git','-C',repo,'show','83ac87b689:'+path])
    if prev!=(root/'runs/original.rs').read_bytes():raise ValueError('wrong base file')
    before=count(prev.decode(),'.rs')
    after=count((repo/path).read_text(),'.rs')
    w.writerow(['production compiler (delta)',path,*[a-b for a,b in zip(after,before)]])

