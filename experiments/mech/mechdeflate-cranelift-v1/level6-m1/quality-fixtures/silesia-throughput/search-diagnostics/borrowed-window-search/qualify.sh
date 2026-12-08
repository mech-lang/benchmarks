#!/bin/zsh
set -eu
root=silesia-throughput
stage="$root/borrowed-window-search"
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
mode="$1"
control="$root/linear-history-refill/walking-stable/worker"
candidate="$stage/$mode/worker"
python3 -B "$evidence/fixture-parity/measure.py" \
    "$suite/evidence/route-memory-tools/fixture-preparation/fixtures.json" \
    "$stage/$mode-full-fixtures" --cycles 3 --actor "candidate=$candidate" \
    --actor "incumbent=$control" --actor libdeflate=./libdeflate
python3 -B "$root/screen.py" "$evidence/fixture-parity/measure.py" "$suite/silesia" \
    "$control" "$candidate" ./libdeflate "$stage/$mode-full-silesia" \
    --focus dickens mozilla mr nci ooffice osdb reymont samba sao webster x-ray xml
