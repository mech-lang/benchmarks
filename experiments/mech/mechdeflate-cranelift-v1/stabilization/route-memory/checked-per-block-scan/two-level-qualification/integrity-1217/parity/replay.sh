#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONPATH="$(cd ../../release-closeout && pwd)"
unset PYTHONOPTIMIZE
umask 077
shasum -a 256 -c SHA256SUMS
python3 -B - <<'PY'
import tarfile
import tempfile
from pathlib import Path
import report,verify,negative
with tempfile.TemporaryDirectory() as out:
    root=Path(out)
    with tarfile.open('observations.tar.gz') as t:
        entries=t.getmembers()
        if len({p.name for p in entries})!=len(entries) or any(not p.isfile() for p in entries):
            raise ValueError('expected unique files')
        t.extractall(root,filter='data')
    verify.main(root)
    negative.check(root)
    report.build(root,root)
    for name in ('scores.csv','exceptions.csv','matched.csv','artifacts.csv','counts.csv'):
        verify.check(Path(name).read_bytes()==(root/name).read_bytes(),name)
    print('All score tables match the retained raw data.')
PY
