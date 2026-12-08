#!/bin/zsh
set -eu
stage=silesia-throughput/flow-register-weights
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
control=silesia-throughput/sampled-register-weights/sample-time/worker

python3 "$evidence/fixture-parity/measure.py" \
  "$suite/evidence/route-memory-tools/fixture-preparation/fixtures.json" \
  "$stage/flow-blend-full-fixtures" --cycles 3 \
  --actor "candidate=$stage/flow-blend/worker" --actor "incumbent=$control" --actor libdeflate=./libdeflate

python3 silesia-throughput/screen.py "$evidence/fixture-parity/measure.py" "$suite/silesia" \
  "$control" "$stage/flow-blend/worker" ./libdeflate "$stage/flow-blend-full-silesia" \
  --focus dickens mozilla mr nci ooffice osdb reymont samba sao webster x-ray xml
