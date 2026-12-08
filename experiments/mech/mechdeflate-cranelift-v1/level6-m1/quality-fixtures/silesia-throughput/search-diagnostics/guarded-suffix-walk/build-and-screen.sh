#!/bin/zsh
set -eu
root=silesia-throughput
stage="$root/guarded-suffix-walk"
prior="$root/guarded-history-fill"
patch="$root/parser-spill-attribution/replay"
base="$root/parser-block-placement"
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
mode="$1"
python3 -B "$stage/project-layout.py" "$prior/scalar-native/region.vcode.gz" "$stage/$mode-unplaced/region.vcode" \
  "$prior/scalar-profile" "$stage/$mode-transform.json" "$stage/$mode-profile" > "$stage/$mode-placement.json"
"$patch/target/release/mech-profiled-block-replay" "$stage/$mode.clif" "$stage/$mode-native" lower-placed "$stage/$mode-profile"
mkdir "$stage/$mode"
python3 -B "$prior/append-parser.py" "$base/placed/program.o" "$base/placed-native" "$stage/$mode-native" \
  "$stage/$mode/program.o" --object-tools "$patch/replace-region.py" > "$stage/$mode/object-report.json"
/usr/bin/clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip fixture-host.o fixture-mech.a "$stage/$mode/program.o" \
  "$suite/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o" \
  -o "$stage/$mode/worker" > "$stage/$mode/link.log" 2>&1
python3 -B "$prior/check-link.py" "$base/placed/program.o" "$base/placed/worker" "$stage/$mode/worker" \
  --object-tools "$patch/replace-region.py" > "$stage/$mode/address-check.json"
python3 -B "$stage/verify.py" "$suite/evidence/route-memory-tools/fixture-preparation/fixtures.json" \
  "$suite/silesia" "$mode" --mech > "$stage/$mode/verified.log" 2>&1
python3 -B "$root/screen.py" "$evidence/fixture-parity/measure.py" "$suite/silesia" \
  "$prior/scalar-stable/worker" "$stage/$mode/worker" ./libdeflate "$stage/$mode-timing" \
  --focus dickens xml webster > "$stage/$mode-timing.log" 2>&1
