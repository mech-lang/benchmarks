#!/bin/zsh
set -eu
stage=silesia-throughput/prepared-suffix-reads
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
control=silesia-throughput/prepared-lookahead/counted/worker

python3 "$evidence/fixture-parity/measure.py" \
  "$suite/evidence/route-memory-tools/fixture-preparation/fixtures.json" \
  "$stage/ending-full-fixtures" --cycles 3 \
  --actor "candidate=$stage/ending/worker" --actor "incumbent=$control" --actor libdeflate=./libdeflate

python3 silesia-throughput/screen.py "$evidence/fixture-parity/measure.py" "$suite/silesia" \
  "$control" "$stage/ending/worker" ./libdeflate "$stage/ending-full-silesia" \
  --focus dickens mozilla mr nci ooffice osdb reymont samba sao webster x-ray xml
