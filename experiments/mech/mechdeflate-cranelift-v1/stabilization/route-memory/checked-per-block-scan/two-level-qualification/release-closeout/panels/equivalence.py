"""Untimed equivalence gate for v1 and batch workers. Never score these calls."""
from pathlib import Path
import json
import subprocess
import sys
from support import checked,read,require,same,sha,write
from references import control
from campaigns import observation
from batch_v2.build import binding
from batch_v2.protocol import case_spec,decode,layout


def compare(stage, package, workers, old, prior, original, out):
    build = binding(workers,package)
    out.mkdir()
    write(out/'binding.json',build)
    _, archived = control(prior,original)
    peers = read(stage/'pinned-peers/pins.json')['actors']
    commands = {'archive':[str(old/'fixture-worker'),str(old/'level12-binding.json'),str(stage/'fixtures.json')],
                'F':[archived['81']['path'],str(original/'bound/metadata.json'),str(stage/'fixtures.json')]}
    for k in ('libdeflate','roc'):
        commands[k] = peers[k]['command']
        checked(Path(commands[k][0]),peers[k]['binary_sha256'])
    public = read(old/'level12-binding.json')
    same(public['archive']['sha256'],sha(package/'lib/libmechdeflate.a'),'same archive')
    checked(old/'fixture-worker',public['fixture_worker']['sha256'])
    write(out/'before.json',commands)
    actors,roles,cases,oracle = layout(stage,'forward',dict(control='F',candidate='archive'),False)
    for slot in actors:
        actor = roles[slot]
        requests = b''.join(f'C\t{i}\t1\nNNN'.encode() for i,_ in cases)+b'Q\n'
        old_run = subprocess.run(commands[actor],input=requests,capture_output=True)
        (out/(actor+'.v1')).write_bytes(old_run.stdout)
        (out/(actor+'.stderr')).write_bytes(old_run.stderr)
        old_run.check_returncode()
        lines = iter(old_run.stdout.decode().splitlines())
        same(next(lines),'SESSION_READY','startup')
        require(old_run.stderr.startswith(b'CLEANUP '),'cleanup')
        invalid = {}
        with (out/(actor+'.v2')).open('xb') as log:
            for i,case in cases:
                name = case['name']
                same(next(lines),'CASE_READY\t'+name,'case')
                for j in range(3):
                    v = json.loads(next(lines))
                    same(v['sample'],j,'sample')
                    same(bool(v['profile']),j==2,'profile')
                    if j!=2:
                        observation(v,actor,case,oracle[name],j,'archive',invalid)
                same(next(lines),'CASE_DONE\t'+name,'case done')
                spec = case_spec(workers,case,oracle[name],actors,roles,build['workers'])
                p = subprocess.run(spec['workers'][slot]['argv'],input=b'BBQ',capture_output=True)
                log.write(name.encode()+b'\n'+p.stdout+p.stderr)
                log.flush()
                p.check_returncode()
                header,first,row,footer = p.stdout.decode().splitlines()
                same(header,'ready batch-v2 '+actor+' 125 3','startup')
                same(footer,'released','release')
                same(p.stderr,b'','stderr')
                decode(first,spec,slot,0,warm=False)
                decode(row,spec,slot,1)
        same(next(lines,None),None,'v1 extra')
        write(out/(actor+'.v1-zero.json'),invalid)
        print(actor,len(cases),'v1 and v2 agree',sum(x['count'] for x in invalid.values()),'v1 zeros',flush=True)
    same(binding(workers,package),build,'unchanged workers')


if __name__=='__main__':
    compare(*(Path(p).resolve() for p in sys.argv[1:]))
