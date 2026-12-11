from pathlib import Path
from hashlib import file_digest
import json,sys,subprocess

release,reference,closed,root,out=map(Path,sys.argv[1:])
actors={'library':release/'public-drivers/level6-actor',
        'source':closed,
        'serial':reference/'level6/inputs/serial-parent/worker',
        'parallel':reference/'level6/inputs/actors/mech/worker',
        'libdeflate':reference/'level6/inputs/actors/libdeflate'}
def digest(p):
    with p.open('rb') as fp:
        return file_digest(fp,'sha256').hexdigest()
def read(p):
    return json.loads(p.read_bytes())
expected=read(release/'level6-full/verified.json')
pins=read(root/'final-parallel/pins.json')['file_sha256']
identities={k:digest(p) for k,p in actors.items()}
assert identities['parallel']==pins['actors/mech/worker']
assert identities['serial']==pins['serial-parent/worker']
assert identities['libdeflate']==pins['actors/libdeflate']
assert identities['source']=='344f596ec9cbf1a6239ac4e68cd29fcf0ac01a1e17ab918bf60f117d4253d53d'
assert identities['library']==read(release/'public-drivers/level6-binding.json')['actor']['sha256']
fixtures=read(reference/'level6/fixtures.json')
rows={}
for name in ('xml','x-ray','nci','prefix-natural-131072','prefix-natural-1048576'):
    if name.startswith('prefix-'):
        c=next(x for x in fixtures if x['name']==name)
        suite='fixtures'
    else:
        c=dict(input=str(reference/'level6/silesia'/name),prefix=str(release/'level6-full/empty-prefix'),prefix_bytes=0,capacity=0)
        suite='silesia'
    for role,worker in actors.items():
        p=subprocess.run([worker,c['input'],c['prefix'],str(c['capacity'])],input=b'1\n0\n',capture_output=True)
        assert p.returncode==0,(name,role,p.returncode,p.stderr[:320])
        ready,sample=p.stdout.splitlines()
        assert ready==b'READY'
        ns,size=map(int,sample.split())
        assert size-c['prefix_bytes']==expected[suite][name]['libdeflate' if role=='libdeflate' else 'mech']['bytes']
        rows.setdefault(name,{})[role]=dict(ns=ns,bytes=size-c['prefix_bytes'])
        print(name,role,round(ns/1e6,4),flush=True)
        out.write_text(json.dumps(dict(identities=identities,rows=rows),indent=2)+'\n')
