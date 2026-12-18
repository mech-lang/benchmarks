#!/usr/bin/env bash
set -euo pipefail
umask 077
here=$(cd "$(dirname "$0")" && pwd)
parent=$(dirname "$here")
out=${1:-$(mktemp -d)}
cd "$here"
export PYTHONPATH="$(cd "$parent/../release-closeout" && pwd):$parent" PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
shasum -a 256 -c followup.sha256
bash "$parent/replay.sh" "$out"
data="$out/data"
tar -xkzf followup.tar.gz -C "$data"
python3 -B subpanel.py "$data"
python3 -B footprint.py "$data"
python3 -B "$parent/compare_footprint.py" "$data/probes/observed/counts.csv" "$data/probes/direct/counts.csv" "$out/direct-deltas.csv"
cmp "$out/direct-deltas.csv" "$data/probes/direct-deltas.csv"
python3 -B "$parent/verify-screens.py" "$data" direct-runs=696 startup-runs=960
python3 -B "$parent/account.py" "$data" "$out/after" full reserve candidate draw candidate-clock controls direct startup
python3 -B wave.py "$data/startup-runs" "$data/review/boundaries.csv" "$out/after"
for f in scorecard.csv points.csv nonwins-or-split.csv direct-ablation.csv wave-summary.csv wave-observations.csv cohort-direct-clocks.csv;do
 cmp "$out/after/$f" "$here/ledger/$f"
done
echo "Reproduced the exact-count and worker measurements in $out"
