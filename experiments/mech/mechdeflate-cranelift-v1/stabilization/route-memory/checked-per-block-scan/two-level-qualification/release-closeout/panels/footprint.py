"""Separate untimed payload and worker observations from the matched timing panel."""
import csv
from pathlib import Path
import subprocess
import sys
from .measure import cases,ORACLE
from support import read,same,checked,blob,require,sha,write

def profile(probe,stage,oracle,out):
    out.mkdir()
    with checked(oracle,ORACLE).open() as f:
        refs={(int(x['level']),x['suite'],x['case']):x for x in csv.DictReader(f)}
    binary = probe/'probe'
    identity = read(probe/'receipt.json')['binary']
    checked(binary,identity)
    rows = []
    for level,suite in [(12,'fixtures'),(12,'corpus'),(6,'sizes'),(6,'fixtures'),(6,'extra'),(6,'corpus')]:
        for group,name,src,prefix,cap in cases(stage,suite):
            base = out/f'{level}-{group}-{name}-{len(src)}'
            cmd = [str(binary),*map(str,(level,len(src),len(prefix),cap))]
            with base.with_suffix('.raw').open('xb') as log,base.with_suffix('.mem').open('xb') as err:
                subprocess.run(cmd,input=src+prefix,stdout=log,stderr=err,check=True)
            digest,plain,pre,size,faults,rss=base.with_suffix('.raw').read_text().split()
            same((plain,pre),(blob(src),blob(prefix)),'input')
            if group in ('fixtures','silesia'):
                ref=refs[level,group,name]
                same((digest,size),(ref['mech_sha'],ref['mech_bytes']),'output')
            *backings,end=base.with_suffix('.mem').read_text().splitlines()
            require(all(x.startswith('backing ') for x in backings),'backing inventory')
            first,*values=end.split()
            same(first,'heap','accounting')
            counters=dict(zip(['parallel_batches','workers','allocations','requested_bytes','zero_bytes',
                               'peak_payload','copied','work'],map(int,values),strict=True))
            mapped=sum(int(x.split()[1]) for x in backings if x.endswith(' true'))
            rows.append(dict(level=level,group=group,name=name,bytes=len(src),src=plain,prefix=pre,
               output=digest,compressed=int(size),rss=int(rss),faults=int(faults),mapped=mapped,**counters))
    checked(binary,identity)
    same(len(rows),354,'inventory')
    with (out/'counts.csv').open('x') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows),sha(out/'counts.csv'))


if __name__=='__main__':
    profile(*(Path(x).resolve() for x in sys.argv[1:]))
