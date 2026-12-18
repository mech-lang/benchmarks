#!/usr/bin/env bash
set -euo pipefail
umask 077
here=$(cd "$(dirname "$0")" && pwd)
parent=$(dirname "$here")
out=${1:-$(mktemp -d)}
cd "$here"
export PYTHONPATH="$(cd "$parent/../release-closeout" && pwd):$parent" PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
shasum -a 256 -c diagnostics.sha256
bash "$parent/next/replay.sh" "$out"
data="$out/data"
tar -xkzf diagnostics.tar.gz -C "$data"
python3 -B recheck.py "$data"
python3 -B "$parent/verify-screens.py" "$data" tree-runs=696 demand-runs=960 reference-runs=960
for suite in demand reference;do
    mkdir "$out/$suite"
    python3 -B "$parent/next/wave.py" "$data/$suite-runs" "$data/review/boundaries.csv" "$out/$suite"
    for csv in wave-summary.csv wave-observations.csv;do
        cmp "$out/$suite/$csv" "$data/$suite-runs/$csv"
    done
done
python3 -B ledger.py "$data" "$out/checks"
for f in "$here"/ledger/*.csv;do
    cmp "$f" "$out/checks/$(basename "$f")"
done
echo "Reconstructed the development evidence in $out"
