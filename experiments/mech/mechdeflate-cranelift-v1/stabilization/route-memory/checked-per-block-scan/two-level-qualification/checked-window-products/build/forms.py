import sys,subprocess,shlex,json,hashlib
from pathlib import Path
trial=Path(sys.argv[1])
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def require_confirmation(level):
    src=trial/('level'+str(level)); folder=src/'decoded'
    folder.mkdir(exist_ok=True)
    args=shlex.split((trial/('level'+str(level)+'.command')).read_text())
    args[-2:]=[str(folder),'bytecode']
    (folder/'command').write_text(shlex.join(args)+'\n')
    with (folder/'build.log').open('wb') as out:
        status=subprocess.run(args,stdout=out,stderr=subprocess.STDOUT)
    print(level,status.returncode,flush=True)
    status.check_returncode()
    a=read(src/'report.json')
    b=read(folder/'report.json')
    assert a['source_revision']==b['source_revision']
    assert a['checked_admission_inventory']==b['checked_admission_inventory']
    assert a['object_attempts'][-1]['checked_resources']==b['object_attempts'][-1]['checked_resources']
    for f in ('diagnostic.o','program.mbc'):
        assert sha(src/f)==sha(folder/f)
    out={'source_and_decoded_object_sha256':sha(src/'diagnostic.o'),'bytecode_sha256':sha(src/'program.mbc'),'same_revision':True,'same_inventory':True,'same_checked_resources':True}
    print(level,out,flush=True)
    (folder/'results.json').write_text(json.dumps(out,indent=2)+'\n')
for level in [12,6]:
    require_confirmation(level)
