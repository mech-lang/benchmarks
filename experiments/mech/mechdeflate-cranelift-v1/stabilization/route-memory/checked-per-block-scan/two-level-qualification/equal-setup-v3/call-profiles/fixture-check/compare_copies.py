"""Compare an additional pinned worker to the existing short-copy trials."""
import argparse
import csv
from pathlib import Path
import subprocess
import sys
import tempfile
from verify24 import HERE, build, digest, replay, same, scores
from verify24h import sizes

CONTROLS = ('check23d', 'check24f', 'check24g', 'check24h', 'check24i')


def python(folder, *args):
    subprocess.run([sys.executable, '-B', *args], check=True, cwd=folder,
                   stdout=subprocess.DEVNULL)


def compare(tag, root):
    label = 'check' + tag
    labels = (*CONTROLS, label)
    builds = {k: build(k) for k in labels}
    for row in builds.values():
        same(row[0], builds[CONTROLS[0]][0])
    same(builds['check24g'][2:], builds[label][2:])
    if builds['check24g'][1] == builds[label][1]:
        raise ValueError('expected runtime change')
    results = root / ('results' + tag)
    rounds = root / ('rounds' + tag)
    python(HERE, 'compare17.py', results, *labels)
    python(HERE, 'paired_rounds.py', rounds, *labels)
    with (rounds / 'paired.csv').open() as f:
        rows = list(csv.DictReader(f))
    with (rounds / 'builds.csv').open('x') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['build', 'original', 'paired', 'both', 'short_mech_ns', 'short_mech_cpu_ns',
                         'short_c_ns', 'short_c_cpu_ns', 'codegen', 'runtime', 'wrapper', 'source', 'tests'])
        for k in labels:
            writer.writerow([k, *scores(k, rows), *sizes(k)])

    panel = HERE / 'short24'
    directories = []
    for suffix in ('', '24h', '24i', tag):
        destination = root / 'short24' / ('results' + suffix)
        if root != HERE:
            destination.parent.mkdir(exist_ok=True)
            args = ['repeat.py', 'replay', 'check' + suffix] if suffix else ['probe.py', 'replay']
            python(panel, *args, 'raw' + suffix, destination)
        directories.append(destination)
    dest = directories[-1]
    python(panel, 'deltas.py', directories[0], 'check24g', dest, label, dest / 'from24g.csv')
    with (dest / 'summary.md').open('x') as f:
        subprocess.run([sys.executable, '-B', 'show.py', *directories], cwd=panel, stdout=f, check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('tag')
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    if not args.tag.isalnum() or 'check' + args.tag in CONTROLS:
        parser.error('expected a new build suffix')
    if not args.verify:
        compare(args.tag, HERE)
        return
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        for label in (*CONTROLS, 'check' + args.tag):
            replay(label, tmp)
        compare(args.tag, tmp)
        for path in tmp.rglob('*'):
            if path.is_file() and not path.relative_to(tmp).parts[0].startswith('check'):
                same(digest(path), digest(HERE / path.relative_to(tmp)))
    print('All fixture and short-panel ledgers and generated comparisons matched.')


if __name__ == '__main__':
    main()
