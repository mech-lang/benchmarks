"""Resolve development CPU samples against the exact linked Mach-O."""
from bisect import bisect_right
from collections import Counter
import csv
import os
from pathlib import Path
import subprocess
import sys

from .measure import ORACLE,cases
from support import blob,checked,require,same,sha,write


def collect(exe,stage,oracle,root):
    root.mkdir()
    nm = subprocess.check_output(['nm','-nm',exe],text=True)
    functions = [(int(x[:16],16),x.split()[-1]) for x in nm.splitlines() if '(__TEXT,__text)' in x]
    addresses = [x for x,_ in functions]
    require(addresses==sorted(addresses),'symbol order')
    write(root/'source.json',dict(kind='profile only',sha256=sha(exe),symbols=functions))
    with checked(oracle,ORACLE).open() as f:
        streams = {(int(x['level']),x['case']):x['mech_sha'] for x in csv.DictReader(f)}
    def run(name,level,src,pre,cap,calls,mode):
        require(not pre,'sampler requires empty prefix')
        base = root/f'{level}-{name}-{mode}'
        cmd = [str(exe),str(level),str(len(src)),str(cap),str(calls),str(mode)]
        with base.with_suffix('.raw').open('xb') as out,base.with_suffix('.stderr').open('xb') as err:
            subprocess.run(cmd,input=src,stdout=out,stderr=err,check=True)
        before,after,fields,*pcs = base.with_suffix('.raw').read_text().splitlines()
        same(before.split()[1:],after.split()[1:],'postflight')
        same(before.split()[1:],[streams[level,name],blob(src),blob(pre)],'pinned output')
        same(int(fields.split()[3]),len(pcs),'pc inventory')
        counts,spots = Counter(),Counter()
        for pc in pcs:
            addr = int(pc,16)
            index = bisect_right(addresses,addr)-1
            if index<0 or addr>=addresses[-1]+4096:
                counts['shared or unresolved']+=1
                continue
            fn = functions[index][1]
            counts[fn]+=1
            spots[f'{fn}+{addr-addresses[index]:#x}']+=1
        summary=dict(command=cmd,samples=len(pcs),minor_faults=int(fields.split()[4]),
                     peak_process_bytes=int(fields.split()[5]),symbols=counts.most_common(),hot=spots.most_common())
        write(base.with_suffix('.json'),summary)
        print(level,name,mode,len(pcs),[(func[:60],n) for func,n in counts.most_common(4)],flush=True)
    for group,name,src,pre,cap in cases(stage,'stress'):
        run(name,12,src,pre,cap,6 if group=='silesia' else 18000000//len(src),0)
    for level in [6,12]:
        run('empty',level,b'',b'',5,2000000,0)
        run('empty',level,b'',b'',5,75000,2)


if __name__=='__main__':
    collect(*(Path(p).resolve() for p in sys.argv[1:]))
