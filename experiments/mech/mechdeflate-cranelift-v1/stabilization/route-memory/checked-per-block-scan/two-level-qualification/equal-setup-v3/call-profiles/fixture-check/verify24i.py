"""Replay the slice-copy control, including the two earlier short-copy panels."""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path
from verify24 import HERE, build, digest, replay, same, scores
from verify24h import LABELS as PREVIOUS, sizes


def main():
    labels = (*PREVIOUS, 'check24i')
    builds = {label: build(label) for label in labels}
    for row in builds.values():
        same(row[0], builds[labels[0]][0])
    for name in ('check24h', 'check24i'):
        same(builds['check24g'][2:], builds[name][2:])
    same(len({builds[k][1] for k in labels[-3:]}), 3)
    with tempfile.TemporaryDirectory() as root:
        tmp = Path(root)
        for label in labels:
            replay(label, tmp)
        for script, folder in [('compare17.py', 'results24i'), ('paired_rounds.py', 'rounds24i')]:
            subprocess.run([sys.executable, '-B', script, tmp / folder, *labels],
                           cwd=HERE, check=True, stdout=subprocess.DEVNULL)
            for path in (tmp / folder).glob('*.csv'):
                same(digest(path), digest(HERE / folder / path.name))
        panel = HERE / 'short24'
        for tag in ('', '24h', '24i'):
            out = tmp / ('short-' + tag)
            args = ['repeat.py', 'replay', 'check' + tag] if tag else ['probe.py', 'replay']
            subprocess.run([sys.executable, '-B', *args, 'raw' + tag, out], cwd=panel, check=True)
            for path in out.glob('*.csv'):
                same(digest(path), digest(panel / ('results' + tag) / path.name))
        for old, label, name in [('', 'check24g', 'from24g.csv'), ('24h', 'check24h', 'from24h.csv')]:
            subprocess.run([sys.executable, '-B', 'deltas.py', tmp / ('short-' + old), label,
                            tmp / 'short-24i', 'check24i', tmp / name], cwd=panel, check=True)
            same(digest(tmp / name), digest(panel / 'results24i' / name))
    with (HERE / 'rounds24i/paired.csv').open() as f:
        rows = list(csv.DictReader(f))
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['build', 'original', 'paired', 'both', 'short_mech_ns', 'short_mech_cpu_ns',
                     'short_c_ns', 'short_c_cpu_ns', 'codegen', 'runtime', 'wrapper', 'source', 'tests'])
    for label in labels:
        writer.writerow([label, *scores(label, rows), *sizes(label)])


if __name__ == '__main__':
    main()
