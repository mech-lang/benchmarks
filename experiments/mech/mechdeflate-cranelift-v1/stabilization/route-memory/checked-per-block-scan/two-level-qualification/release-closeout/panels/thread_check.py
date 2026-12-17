"""Exercise and count physical workers in diagnostic processes. No release worker is interposed."""
import csv
import os
from pathlib import Path
import subprocess
import sys
from .measure import cases
from support import checked, read, require, same, sha, write, HERE

def run(probe, stage, previous, out):
    out.mkdir()
    binary = probe/'probe'
    identity = read(probe/'receipt.json')['binary']
    checked(binary,identity)
    hook = out/'observe.dylib'
    src = HERE/'replay-support/observe.c'
    subprocess.run(['cc','-std=c11','-O2','-dynamiclib','-pthread',src,'-o',hook],check=True)
    env = dict(os.environ,DYLD_INSERT_LIBRARIES=str(hook))
    env.pop('MECH_TEST_STRIPE_FAILURE',None)
    write(out/'run.json',dict(probe=identity,hook=sha(hook),observer=sha(src),program=sha(Path(__file__))))
    rows=[]
    for group,name,data,prefix,cap in cases(stage,'sizes'):
        key = f'6-{group}-{name}-{len(data)}'
        base = previous/key
        expected = base.with_suffix('.raw').read_text().split()[:4]
        workers = int(base.with_suffix('.mem').read_text().splitlines()[-1].split()[2])
        cmd = [str(binary),'6',str(len(data)),str(len(prefix)),str(cap)]
        for fail in (0,1):
            target = out/(key+'-'+str(fail))
            env2 = env if not fail else dict(env,MECH_TEST_STRIPE_FAILURE='1')
            with target.with_suffix('.raw').open('xb') as log,target.with_suffix('.mem').open('xb') as err:
                subprocess.run(cmd,input=data+prefix,stdout=log,stderr=err,env=env2,check=True,timeout=60)
            same(target.with_suffix('.raw').read_text().split()[:4],expected,'fallback output')
            *_,meter,last=target.with_suffix('.mem').read_text().splitlines()
            require(last.startswith('worker_threads_created='),'interposition')
            n=int(last.split('=')[1])
            same(meter.split()[0],'heap','trace')
            observed=int(meter.split()[2])
            if not fail:
                same(observed,workers,'index')
            else:
                same(observed,0,'first stripe failure')
            rows.append(dict(name=name,length=len(data),fail=fail,workers_created=n,index_workers=observed,
                            compressed=expected[-1],output=expected[0]))
    same(len(rows),240,'all inputs')
    checked(binary,identity)
    with (out/'threads.csv').open('x') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    print(len(rows),sha(out/'threads.csv'))


if __name__=='__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
