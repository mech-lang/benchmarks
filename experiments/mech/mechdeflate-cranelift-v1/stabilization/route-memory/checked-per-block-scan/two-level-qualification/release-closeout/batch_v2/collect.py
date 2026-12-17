"""Serial controller. Store worker replies verbatim before validating them."""
import gzip
import subprocess
from pathlib import Path
from contextlib import ExitStack

from support import checked, require, same, sha, write
from .protocol import VERSION, layout, case_spec, schedule, decode
from .verify import verify_leg


def collect_case(folder, spec, actors, index):
    folder.mkdir()
    write(folder/'spec.json',spec)
    processes = {}
    with ExitStack() as stack:
        trace = stack.enter_context(gzip.open(folder/'raw.tsv.gz','xt',compresslevel=1))
        def request(actor, cmd=''):
            proc = processes[actor]
            if cmd:
                proc.stdin.write(cmd.encode('ascii'))
                proc.stdin.flush()
            line = proc.stdout.readline().decode('ascii')
            trace.write(actor+'\t'+line)
            require(line.endswith('\n'),actor+' ended before a complete answer')
            return line[:-1]

        def stop(proc):
            if proc.poll() is None:
                proc.kill()
            proc.wait()
            proc.stdin.close()
            proc.stdout.close()

        for actor in actors:
            w = spec['workers'][actor]
            path = folder/(actor+'.stderr')
            checked(Path(w['argv'][0]),w['binary'])
            proc = subprocess.Popen(w['argv'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                                    stderr=stack.enter_context(path.open('xb')))
            processes[actor] = proc
            stack.callback(stop,proc)
            same(request(actor),'ready batch-v2 '+w['role']+' 125 3','M1 startup')
        warm = {}
        for actor in actors[::-1] if index%2 else actors:
            warm[actor] = decode(request(actor,'W'),spec,actor,0)
            decode(request(actor,'B'),spec,actor,1)
        write(folder/'warmups.json',warm)
        for k,order in enumerate(schedule(actors,index),start=2):
            for actor in order:
                decode(request(actor,'B'),spec,actor,k)
        for actor in actors:
            decode(request(actor,'B'),spec,actor,50)
            same(request(actor,'Q'),'released','ownership')
            same(processes[actor].stdout.read(),b'','extra output')
            same(processes[actor].wait(),0,'exit')
            w = spec['workers'][actor]
            checked(Path(w['argv'][0]),w['binary'])


def collect_leg(out, stage, direction, smoke, pair, dest, build, code, balanced, log_ratio):
    actors,roles,cases,oracle = layout(stage,direction,pair,smoke)
    root = out/'fixtures'
    root.mkdir()
    write(root/'pins.json',dict(build=build,actors=roles,direction=direction,protocol=VERSION))
    calls = 0
    rows = []
    for i,case in cases:
        name = case['name']
        spec = case_spec(dest,case,oracle[name],actors,roles,build['workers'])
        collect_case(root/name,spec,actors,i)
        rows.append([name,sha(root/name/'raw.tsv.gz')])
        calls += spec['count']*48*len(actors)
    write(root/'complete.json',dict(timed_calls=calls,rows=rows))
    return verify_leg(out,stage,direction,smoke,pair,dest,build,code,balanced,log_ratio)
