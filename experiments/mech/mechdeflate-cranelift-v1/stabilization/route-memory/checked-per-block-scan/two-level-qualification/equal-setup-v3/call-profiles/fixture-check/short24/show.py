"""Read-only comparison of the balanced short panel and an optional extra run."""
import csv
from pathlib import Path
from statistics import median
import sys

def data(path):
    with path.open() as f:
        return list(csv.DictReader(f))

def report(folders):
    rows = []
    times = []
    for folder in folders:
        rows.extend(data(folder / 'ledger.csv'))
        times.extend(data(folder / 'totals.csv'))
    builds = list(dict.fromkeys(r['build'] for r in rows))
    print('## Reuse by input length\n')
    print('The cells show median Mech / C elapsed ns per call, grouped across capacities, run orders and levels. Only Level 6 includes eight bytes.\n')
    print('| Build | Prefix bytes | ' + ' | '.join(map(str, range(9))) + ' |')
    print('|---|' + '---:|' * 10)
    for build in builds:
        short = [r for r in rows if r['build'] == build and r['policy'] == 'reuse']
        if len(short) != 272:
            raise ValueError(build)
        for p in range(4):
            cells = []
            for n in range(9):
                rs = [r for r in short if int(r['prefix_bytes']) == p and int(r['input_bytes']) == n]
                if len(rs) != (4 if n == 8 else 8):
                    raise ValueError((build, p, n))
                cells.append(' / '.join(f"{median(float(r[k+'_ns']) for r in rs):.2f}" for k in ('mech','c')))
            print('| ' + ' | '.join([build, str(p), *cells]) + ' |')
    print('\n## Total timed work\n')
    print('Each cell gives elapsed time / total process CPU in milliseconds across both orders. Each role used one thread and ran 1,671,168 calls.\n')
    print('| Build | Reuse Mech | Reuse C | Fresh Mech | Fresh C |')
    print('|---|---:|---:|---:|---:|')
    for build in builds:
        cells = []
        for policy in ('reuse','fresh'):
            for codec in ('Mech','C'):
                rs = [t for t in times if (t['build'], t['policy'], t['codec']) == (build, policy, codec)]
                if sum(int(t['calls']) for t in rs) != 1671168 or any(t['threads'] != '1' for t in rs):
                    raise ValueError((build, policy, codec))
                cells.append(' / '.join(f'{sum(int(t[k]) for t in rs)/1e6:.3f}' for k in ('elapsed_ns', 'process_cpu_ns')))
        print('| ' + ' | '.join([build, *cells]) + ' |')

if __name__ == '__main__':
    report(list(map(Path, sys.argv[1:])))
