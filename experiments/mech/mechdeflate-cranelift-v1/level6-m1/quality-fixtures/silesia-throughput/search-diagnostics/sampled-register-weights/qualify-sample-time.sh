#!/bin/zsh
set -eu
stage=silesia-throughput/sampled-register-weights
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
control=silesia-throughput/split-suffix-reads/eager/worker

python3 "$evidence/fixture-parity/measure.py" \
  "$suite/evidence/route-memory-tools/fixture-preparation/fixtures.json" \
  "$stage/sample-time-full-fixtures" --cycles 3 \
  --actor "candidate=$stage/sample-time/worker" --actor "incumbent=$control" --actor libdeflate=./libdeflate

python3 silesia-throughput/screen.py "$evidence/fixture-parity/measure.py" "$suite/silesia" \
  "$control" "$stage/sample-time/worker" ./libdeflate "$stage/sample-time-full-silesia" \
  --focus dickens mozilla mr nci ooffice osdb reymont samba sao webster x-ray xml
