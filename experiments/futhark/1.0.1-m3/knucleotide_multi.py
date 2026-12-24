from probe import *
from native_process import one
from mech_aot_run import PINS, preflight, inspect, BUSY
BUSY.update({'ghc','ghc-9.10.3','cabal','futhark','clang-22','app'})
import fcntl,statistics
inputs=Path('/private/tmp/blood-publish-ac/.build/inputs')
def measure(profiles, dest, rounds):
    report={'hardware':inspect('sysctl','-n','machdep.cpu.brand_string'),'os':inspect('sw_vers'),
            'power':preflight(),'settings':inspect('pmset','-g','custom'),'compiler':inspect(str(here/'futhark'),'--version'),
            'compiler_sha256':sha(here/'futhark'),'compiler_revision':'d0da31fa3fa0bcec430842b47cf7240692ac61c3',
            'clang':inspect(clang,'--version'),'workers':8,'trials':rounds,'programs':{},'runs':[],
            'inputs':PINS,'corpus_sha256':sha(CORPUS/'manifest.json'),'adapter_sha256':sha(here/'futhark.c')}
    assert report['hardware']=='Apple M3' and report['power']=="Now drawing from 'AC Power'" and 'lowpowermode0' in ''.join(report['settings'].split('AC Power:')[-1].split())
    report['source_pins']={str(p.relative_to(here)):sha(p) for p in (here/'stdlib').glob('*.fut')}
    report['source_pins'].update({'futhark.c':sha(here/'futhark.c')})
    report['source_pins'].update({f'sources/{name}.fut':sha(here/'sources'/(name+'.fut')) for name in profiles})
    report['source_pins'].update({str(p.relative_to(here)):sha(p) for p in (here/'lib').rglob('*.fut')})
    report['controller_sha256']=sha(here/'knucleotide_multi.py')
    report['process_sha256']=sha(root/'tools/qualification/native_process.py')
    report['build_sha256']=sha(here/'probe.py')
    assert all(sha(inputs/k/'stdout.bin')==digest for k,digest in PINS.items())
    for name in profiles:
        meta=json.loads((here/'build'/name/'verification.json').read_bytes())
        assert all(c['passed'] for c in meta['bounded']),name
        assert meta['source_sha256']==sha(here/'sources'/(name+'.fut'))
        assert meta['binary_sha256']==sha(here/'build'/name/'app')
        for key in ['command','link']:
            meta[key]=[a.replace(str(here),'$WORK') for a in meta[key]]
        report['programs'][name]=meta
    dest.parent.mkdir(exist_ok=True)
    assert not dest.exists()
    def save():
        temp=dest.with_suffix('.tmp')
        temp.write_text(json.dumps(report,indent=2)+'\n');temp.replace(dest)
    save()
    with tempfile.TemporaryDirectory(dir=here) as d:
        for trial in range(1,rounds+1):
            for name in profiles[::1 if trial%2 else -1]:
                b=name.split('-')[0]
                n,size,digest=FULL[b]
                app=here/'build'/name/'app'
                assert preflight()==report['power'] and sha(app)==report['programs'][name]['binary_sha256']
                assert all(sha(here/k)==v for k,v in report['source_pins'].items())
                inp='regex' if b=='regexredux' else 'large' if b in STDIN_BENCHES else None
                path=inputs/inp/'stdout.bin' if inp else '/dev/null'
                args=[] if inp else [str(n)]
                out=Path(d)/'run'
                r=one([app,*args],path,out,1800)
                assert preflight()==report['power'] and inspect('pmset','-g','custom')==report['settings']
                r.pop('pid')
                r['command'][0]=f'$WORK/build/{name}/app'
                r['stdin']=f'$INPUT/{inp}' if inp else '/dev/null'
                for stream in ['stdout','stderr']:r[stream].pop('path')
                r.update(profile=name,benchmark=b,trial=trial,binary_sha256=sha(app))
                if b=='nbody':
                    size,digest=26,'3e6c9ef9d26cfe312a4cd8e1b81b3f671b88fbce84de543e8c23c206a942504d'
                r['valid']=r['exit_code']==0 and not r['timed_out'] and r['stderr']['bytes']==0 and r['stdout']==dict(bytes=size,sha256=digest)
                report['runs'].append(r);save()
                print(trial,name,r['elapsed_seconds'],r['valid'],flush=True)
                if not r['valid']:
                    print('Rejected',r['stdout'],(out/'stderr.bin').read_bytes()[:150],flush=True)
                shutil.rmtree(out)
                if not r['valid']:raise RuntimeError('Full-size validation failed')
    report['completed']=True;save()
    for name in profiles:
        vals=[r['elapsed_seconds'] for r in report['runs'] if r['profile']==name and r['valid']]
        if len(vals)==rounds:print(name,statistics.median(vals),flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('destination',type=Path)
    parser.add_argument('rounds',type=int)
    parser.add_argument('profiles',nargs='+')
    a=parser.parse_args()
    with open('/tmp/mech-clbg-timing.lock','a+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        measure(a.profiles,a.destination,a.rounds)
