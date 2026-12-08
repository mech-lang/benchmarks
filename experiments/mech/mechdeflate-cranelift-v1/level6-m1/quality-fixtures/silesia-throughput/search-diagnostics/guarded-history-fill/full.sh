#!/bin/zsh
set -eu
stage=silesia-throughput/guarded-history-fill
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
control="$(python3 -B -c 'from pathlib import Path; import json, sys; print(json.loads(Path(sys.argv[1]).read_text())["worker"])' "$stage/starting-qualification.json")"
mode="$1"
candidate="$stage/$mode/worker"
python3 -B "$evidence/fixture-parity/measure.py" \
  "$suite/evidence/route-memory-tools/fixture-preparation/fixtures.json" \
  "$stage/$mode-full-fixtures" --cycles 3 --actor "candidate=$candidate" \
  --actor "incumbent=$control" --actor libdeflate=./libdeflate
python3 -B silesia-throughput/screen.py "$evidence/fixture-parity/measure.py" "$suite/silesia" \
  "$control" "$candidate" ./libdeflate "$stage/$mode-full-silesia" \
  --focus dickens mozilla mr nci ooffice osdb reymont samba sao webster x-ray xml
