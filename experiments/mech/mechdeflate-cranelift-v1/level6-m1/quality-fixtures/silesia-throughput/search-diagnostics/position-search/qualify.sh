#!/bin/zsh
set -eu
root=silesia-throughput
stage="$root/position-search"
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
control="$root/parser-block-placement/placed/worker"
candidate="$stage/position-dispatch/worker"
python3 -B "$evidence/fixture-parity/measure.py" \
    "$suite/evidence/route-memory-tools/fixture-preparation/fixtures.json" \
    "$stage/position-dispatch-full-fixtures" --cycles 3 --actor "candidate=$candidate" \
    --actor "incumbent=$control" --actor libdeflate=./libdeflate
python3 -B "$root/screen.py" "$evidence/fixture-parity/measure.py" "$suite/silesia" \
    "$control" "$candidate" ./libdeflate "$stage/position-dispatch-full-silesia" \
    --focus dickens mozilla mr nci ooffice osdb reymont samba sao webster x-ray xml
