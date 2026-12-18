"""Controlled corruptions in an isolated replay directory only."""
from pathlib import Path
import json
import verify

def check(root):
    d=root/'equality/kraft7'
    fixture=d/'short'
    verify.subpanel.PLANS['short']=verify.digest(fixture/'plan.json')
    files=d/'file-results'
    stored=verify.load(files/'plan.json')
    archive=stored['archive']
    pin=verify.digest(files/'plan.json')
    def file_replay():
        verify.files(files,archive,pin)
    def short_replay():
        verify.subpanel.replay(fixture)
    def reject(path,mutate,run):
        before=path.read_bytes()
        try:
            new=mutate(json.loads(before))
            path.write_text(json.dumps(new,indent=2)+'\n')
            try:
                run()
            except (ValueError,KeyError):
                return
            raise RuntimeError('tamper accepted '+str(path))
        finally:
            path.write_bytes(before)
    file_replay()
    first=files/'session-1/forward-A/silesia-observations/x-ray.json'
    def null_tick(row):
        ticks=row['blocks'][0]['ns']
        ticks[next(iter(ticks))]=0
        return row
    def wrong_worker(row):
        slots=row['slots']
        slots[next(iter(slots))]['sha256']='0'*64
        return row
    def missing(row):
        row['blocks'].pop()
        return row
    reject(first,null_tick,file_replay)
    reject(first,missing,file_replay)
    reject(first.parent.parent/'silesia-binding.json',wrong_worker,file_replay)
    reject(files/'scores.json',lambda a:a[:-1],file_replay)
    reject(files/'scores.json',lambda a:[dict(a[0],change_percent=-100)]+a[1:],file_replay)
    reject(files/'plan.json',lambda a:dict(a,archive='0'*64),file_replay)
    spec=fixture/'session-1/forward-A/16384-distribution-change/spec.json'
    for key in ('expected','input','prefix'):
        reject(spec,lambda a:dict(a,**{key:'0'*64}),short_replay)
    reject(spec,lambda a:dict(a,count=0),short_replay)
    file_replay()
    pin_object=verify.load(d/'module/manifest.json')['module']['sha256']
    def build_replay():
        verify.require_arm(root,'kraft7',pin_object)
    build_replay()
    reject(d/'module/manifest.json',lambda a:dict(a,compiler_sha256='f'*64),build_replay)
    for key in ('sha256','runtime_abi_sha256','work_policy'):
        reject(d/'module/manifest.json',lambda a:dict(a,module=dict(a['module'],**{key:'0'*64})),build_replay)
    build_replay()
    for name in verify.load(Path(__file__).with_name('inventory.json'))['stream_pairs']:
        folder=root/'equality'/name
        library=verify.load(folder/'combined/manifest.json')['archive_sha256']
        def fresh():
            verify.streams(root,name,library)
        stream=folder/'streams/0.json'
        reject(stream,lambda r:dict(r,raw=r['raw'].splitlines()[0]),fresh)
        reject(stream,lambda r:dict(r,raw=r['raw']+'extra'),fresh)
        reject(stream,lambda r:dict(r,code=1),fresh)
        reject(stream,lambda r:dict(r,prefix='1'*64),fresh)
        fresh()
    print('Rejected eighteen deliberate corruptions and restored all originals.')
