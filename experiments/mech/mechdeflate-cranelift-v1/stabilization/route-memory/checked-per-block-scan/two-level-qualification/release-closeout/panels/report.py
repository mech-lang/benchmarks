"""Recheck every diagnostic batch, then report paired ratios without pooling trials."""
import csv
from pathlib import Path
import sys

from support import checked, read, require, same, sha
from . import measure


def report(root, oracle, output):
    with checked(oracle,measure.ORACLE).open() as f:
        streams = {(int(x['level']),x['suite'],x['case']):x for x in csv.DictReader(f)}
    same(len(streams),186,'expected streams')
    rows = []
    for folder in sorted(root.glob('*/plan.json')):
        plan = read(folder)
        folder = folder.parent
        same(plan['version'],2,'first use boundary')
        binary = checked(Path(plan['path']),plan['sha256'])
        same(plan['driver'],sha(Path(measure.__file__)),'reader')
        same(plan['oracle'],measure.ORACLE,'outputs')
        with (folder/'medians.csv').open() as f:
            saved = list(csv.DictReader(f))
        for i,(case,stored) in enumerate(zip(plan['cases'],saved,strict=True)):
            src = folder/f'{i}.raw'
            same(src.with_suffix('.stderr').read_bytes(),b'','stderr')
            expected = None
            if case['group'] in ('fixtures','silesia'):
                expected = streams[case['level'],case['group'],case['name']]
            values = measure.check(src,case,expected)
            same(stored,{k:str(v) for k,v in values.items()},'saved medians')
            blocks = [{} for _ in range(case['rounds'])]
            for line in src.read_text().splitlines():
                if line.startswith('batch '):
                    j,_,a,_,_,ticks = map(int,line.split()[1:])
                    blocks[j][a] = ticks
            for a,policy in enumerate(('reuse','fresh')):
                ratios = sorted(block[a]/block[a+2] for block in blocks)
                low,high,decision = '', '', 'unresolved'
                if len(ratios)==12:
                    # 2 * (1+12+66) / 4096 outside under independent continuous sampling.
                    low,high = ratios[2],ratios[9]
                    decision = 'below' if high<1 else 'above' if low>1 else 'unresolved'
                mfirst,cfirst = [values[policy+'_'+side+'_first'] for side in ('mech','c')]
                rows.append(dict(run=folder.name,level=case['level'],group=case['group'],
                    name=case['name'],length=case['bytes'],prefix=case['prefix_bytes'],policy=policy,
                    mech_ns=values['mech_'+policy],c_ns=values['c_'+policy],relative=values[policy],
                    mech_startup_ns=values['mech_'+policy+'_startup_ns'],c_startup_ns=values['c_'+policy+'_startup_ns'],
                    mech_first=mfirst,c_first=cfirst,split=(mfirst<1)!=(cfirst<1),
                    paired_low=low,paired_high=high,diagnostic=decision,rss=values['peak_process_bytes'],
                    mech_bytes=values['mech_bytes'],c_bytes=values['c_bytes'],raw_sha256=sha(src),binary=plan['sha256']))
        checked(binary,plan['sha256'])
    require(rows,'empty panel')
    with output.open('x') as out:
        writer = csv.DictWriter(out,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows),sha(output))


if __name__=='__main__':
    report(*(Path(x) for x in sys.argv[1:]))
