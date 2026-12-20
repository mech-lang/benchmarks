"""Verify the common copy trial, comparing both pinned control groups."""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path
from verify24 import HERE, build, digest, patch_lines, replay, same, scores

LABELS = ('check23d', 'check24f', 'check24g', 'check24h')


def sizes(label):
    # The new test hunk shares a file with production code. Separate it.
    counts = patch_lines(label)
    if label != LABELS[-1]:
        return counts
    changes = [0, 0]
    test = False
    for line in (HERE / label / 'changes.patch').read_text().splitlines():
        if line.startswith(('@@ ', 'diff --git')):
            test = line.endswith(' mod copy_ends_tests {')
        elif test and line.startswith(('+', '-')):
            changes[int(line[0] == '-')] += 1
    if not changes[0]:
        raise ValueError('missing guard test')
    for idx, sign in [(1, -1), (4, 1)]:
        a, b = map(int, counts[idx].replace('+', '').split('/-'))
        counts[idx] = f'+{a + sign*changes[0]}/-{b + sign*changes[1]}'
    return counts


def main():
    builds = {label: build(label) for label in LABELS}
    for row in builds.values():
        same(row[0], builds[LABELS[0]][0])
    same(builds['check24g'][2:], builds['check24h'][2:])
    if builds['check24g'][1] == builds['check24h'][1]:
        raise ValueError('identical execution runtime')
    with tempfile.TemporaryDirectory() as root:
        tmp = Path(root)
        for label in LABELS:
            replay(label, tmp)
        for script, folder in [('compare17.py', 'results24h'), ('paired_rounds.py', 'rounds24h')]:
            subprocess.run([sys.executable, '-B', script, tmp / folder, *LABELS],
                           cwd=HERE, check=True, stdout=subprocess.DEVNULL)
            for path in (tmp / folder).glob('*.csv'):
                same(digest(path), digest(HERE / folder / path.name))
        length = HERE / 'short24'
        for script, args, raw, saved in [('probe.py', [], 'raw', 'results'),
                                         ('repeat.py', ['check24h'], 'raw24h', 'results24h')]:
            out = tmp / ('short-' + saved)
            subprocess.run([sys.executable, '-B', script, 'replay', *args, raw, out],
                           cwd=length, check=True)
            for path in out.glob('*.csv'):
                same(digest(path), digest(length / saved / path.name))
    with (HERE / 'rounds24h/paired.csv').open() as f:
        rows = list(csv.DictReader(f))
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['build', 'original', 'paired', 'both', 'short_mech_ns', 'short_mech_cpu_ns',
                     'short_c_ns', 'short_c_cpu_ns', 'codegen', 'runtime', 'wrapper', 'source', 'tests'])
    for label in LABELS:
        writer.writerow([label, *scores(label, rows), *sizes(label)])


if __name__ == '__main__':
    main()
