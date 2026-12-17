#!/bin/bash
# Offline audit of the versioned records. This never runs a compressor.
set -euo pipefail
umask 077
base=$(cd "$(dirname "$0")" && pwd)
cd "$base"
export PYTHONPATH="$(cd ../release-closeout && pwd)"
export PYTHONDONTWRITEBYTECODE=1
out=${1:-$(mktemp -d)}
mkdir "$out/data"
ln -s "$base/prior" "$out/data/prior"
mkdir "$out/data/review"
for name in clocks matched controls; do
    shasum -a 256 -c "$name.sha256"
    tar -xzf "$name.tar.gz" -C "$out/data"
done
data="$out/data"
python3 -B -O recount.py "$data/clock-v2-frozen"
python3 -B -O verify-screens.py "$data" host-timed=2496 full-six=48
python3 -B -O transition.py "$data" "$data/review/boundaries.csv"
python3 -B -O host-effects.py "$data" "$data/review"
python3 -B -O compare_footprint.py "$data/probes/original2/counts.csv" "$data/probes/reserved/counts.csv" "$out/deltas.csv"
cmp "$out/deltas.csv" "$data/probes/deltas.csv"
python3 -B -O cross-window.py "$data/cohort-1" "$data/cohort-reserve"
python3 -B -O account.py "$data" "$out/ledger" full reserve candidate draw candidate-clock controls
for file in scorecard.csv points.csv nonwins-or-split.csv context-ablation.csv reserve-ablation.csv drawn-ablation.csv; do
    cmp "$out/ledger/$file" "$base/ledger/$file"
done
cmp "$data/review/host-effects.csv" "$base/ledger/host-effects.csv"
cmp "$data/review/boundaries.csv" "$base/ledger/boundaries.csv"
python3 -B -O -m panels.test_probes
python3 -B -O -m panels.test_clock
python3 -B -O -m batch_v2.test_protocol "$data/clock-v2-frozen/session-1/forward-A/fixtures/empty" 0
echo "Replayed the development evidence in $out"
