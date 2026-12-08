#!/bin/zsh
set -eu
root=silesia-throughput
stage="$root/guarded-history-fill"
prior="$root/parser-spill-attribution"
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
compiler="$prior/replay/target/release/mech-profiled-block-replay"
mode="$1"
python3 -B "$stage/place-fill.py" "$prior/replay/m1-lower-inspect/region.vcode" \
  "$stage/$mode-lowered/region.vcode" "$root/parser-block-placement/profile" \
  "$stage/$mode-transform.json" "$stage/$mode-profile" > "$stage/$mode-placement.json"
"$compiler" "$stage/$mode-parser.clif" "$stage/$mode-native" lower-placed "$stage/$mode-profile"
mkdir "$stage/$mode"
python3 -B "$prior/replay/replace-region.py" "$root/scan-region-layout/parser/native/program.o" \
  "$prior/controller-matches/270983.bin" "$prior/controller-matches/270983.relocs" \
  "$stage/$mode-native/region.bin" "$stage/$mode-native/region.relocs" _mech_compact_checked_phase_270983 \
  "$stage/$mode/program.o" > "$stage/$mode/object-report.json"
cat "$stage/$mode/object-report.json"
/usr/bin/clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip fixture-host.o fixture-mech.a "$stage/$mode/program.o" \
  "$suite/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o" \
  -o "$stage/$mode/worker" > "$stage/$mode/link.log" 2>&1
python3 -B "$stage/verify.py" "$suite/evidence/route-memory-tools/fixture-preparation/fixtures.json" \
  "$suite/silesia" "$mode" --mech
python3 -B "$root/screen.py" "$evidence/fixture-parity/measure.py" "$suite/silesia" \
  "$root/parser-block-placement/placed/worker" "$stage/$mode/worker" ./libdeflate "$stage/$mode-timing" \
  --focus dickens mozilla nci webster x-ray > "$stage/$mode-timing.log" 2>&1
