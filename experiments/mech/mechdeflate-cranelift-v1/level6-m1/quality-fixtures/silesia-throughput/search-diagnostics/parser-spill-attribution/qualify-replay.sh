#!/bin/zsh
set -eu
root=silesia-throughput
stage="$root/parser-spill-attribution"
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
mode="$1"
control="$(python3 -B -c 'from pathlib import Path; import json,sys; print(json.loads(Path(sys.argv[1]).read_text())["worker"])' "$stage/starting-qualification.json")"

python3 -B "$evidence/fixture-parity/measure.py" \
  "$suite/evidence/route-memory-tools/fixture-preparation/fixtures.json" \
  "$stage/$mode-full-fixtures" --cycles 3 --actor "candidate=$stage/$mode/worker" \
  --actor "incumbent=$control" --actor libdeflate=./libdeflate

python3 -B "$root/screen.py" "$evidence/fixture-parity/measure.py" "$suite/silesia" \
  "$control" "$stage/$mode/worker" ./libdeflate "$stage/$mode-full-silesia" \
  --focus dickens mozilla mr nci ooffice osdb reymont samba sao webster x-ray xml
