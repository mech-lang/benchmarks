"""Create a compact review packet of the two discarded experiments. No executable or third-party source."""
import csv,hashlib,json,os,shutil,sys,tarfile
from pathlib import Path
from io import BytesIO
root=Path('evidence/regression')
root.mkdir()
sys.path.insert(0,str(Path(os.environ['NB'])/'integrity-1217/finish'))
from lines import count
def digest(p):
 with p.open('rb')as f:return hashlib.file_digest(f,"sha256").hexdigest()
files={}
omitted={}
def add(p):
 if p.is_symlink() or p in files or not p.is_file():raise ValueError(p)
 if (p.suffix in ('.o','.rlib','.rmeta','.d','.a','.h','.s') or
         p.name in ('paired','test-guard','archive','file-worker','F','libdeflate','roc','control.rs','pinned_allocator.rs','mechdeflate.h') or
         p.name=='.matched.lock'):
    omitted[str(p)]=[p.stat().st_size,digest(p)]
 else:
    head=p.open('rb').read(8)
    if head.startswith((b'\xcf\xfa\xed\xfe',b'!<arch>')):raise ValueError(p)
    files[p]=digest(p)
for arm in ('span','cold'):
 for key in [Path('round4')/arm,Path('trials')/(arm+'-link')]:
    for entry in sorted(key.rglob('*')):
        if entry.is_file():add(entry)
 for key,row in json.loads(Path('round4/temporary-'+arm+'.json').read_text()).items():
    omitted[key]=row[2:]
 for fn in ['summary.txt','change.patch']:
    shutil.copyfile('round4/'+arm+'/'+fn,root/(arm+'-'+fn))
 for folder in ['identical','rotate']+(['history','combined'] if arm=='cold' else []):
    shutil.copyfile('round4/'+arm+'/'+folder+'/results.csv',root/(arm+'-'+folder+'.csv'))
 for folder in ['first','second']:
    shutil.copyfile('round4/'+arm+'/'+folder+'-report/cases.csv',root/(arm+'-'+folder+'.csv'))
for tag in ['after-base','extent']:
 for name in ['identity.json','link.map','paired']:add(Path('trials')/(tag+'-link')/name)
for name in ['before.rs','change.py','summarize.py','summarize-cold.py','selection.md','compile-cold','select']:
 add(Path('round4')/name)
for name in ['filepanel.py','gate']:add(Path('changes/pilot')/name)
for p in sorted(Path('audit').glob('load-*')):
 if p.is_file() and ('span' in p.name or 'cold' in p.name):add(p)
shutil.copyfile('audit/regression-collect.py',root/'package.py')
shutil.copyfile("audit/regression-replay.py",root/"replay.py")
with (root/'artifacts.csv').open('x') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['path','bytes','sha256'])
 for k,v in sorted(omitted.items()):w.writerow([k,*v])
with (root/'files.csv').open('x') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['path','bytes','sha256'])
 for p,h in sorted(files.items()):w.writerow([str(p),p.stat().st_size,h])
with (root/'loc.csv').open('x') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['category','path','nonblank','noncomment'])
 orig=count(Path('round4/before.rs').read_text(),'.rs')
 for arm in ('span','cold'):
    p=Path('round4')/arm/'new.rs'
    w.writerow(['discarded compiler delta',str(p),*[a-b for a,b in zip(count(p.read_text(),'.rs'),orig)]])
 w.writerow(['production delta since b61861e727','all',0,0])
 for p in sorted(files):
    if p.suffix in ('.rs','.py','.in') or p.name in ('emit-more','link-new','run','gate','select','compile-cold'):
        category='diagnostic or replay including repeated versions'
        if p.name in ('before.rs','new.rs'):category='reference snapshot'
        w.writerow([category,p,*count(p.read_text(),p.suffix)])
 for p in sorted(root.glob('*.py')):w.writerow(['evidence',p.name,*count(p.read_text(),'.py')])
for part,group in [('links',lambda p:p.suffix=='.map'),('records',lambda p:p.suffix!='.map')]:
 with tarfile.open(root/(part+'.tar.gz'),'x:gz',compresslevel=3) as tar:
    for p,h in sorted(files.items()):
        if not group(p):continue
        content=p.read_bytes()
        assert hashlib.sha256(content).hexdigest()==h
        info=tarfile.TarInfo(str(p)); info.size=len(content)
        tar.addfile(info,BytesIO(content))
print(len(files),len(omitted))
