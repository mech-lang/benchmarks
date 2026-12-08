#!/bin/zsh
set -eu
root=silesia-throughput
stage="$root/short-numeric-phase"
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
fixtures="$suite/evidence/route-memory-tools/fixture-preparation/fixtures.json"
mode=full-match-and-contiguous
base="$root/hot-output-appends/hot-full-match"
candidate="$stage/$mode"
mkdir "$candidate"
python3 -B "$stage/patch-short-phase.py" "$base/program.o" "$stage/original-phase.bin" \
    "$stage/short-contiguous-native/region.bin" "$candidate/program.o" \
    --object-tools "$root/parser-spill-attribution/replay/replace-region.py" > "$candidate/object-report.json"
/usr/bin/clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip fixture-host.o fixture-mech.a "$candidate/program.o" \
    "$suite/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o" \
    -o "$candidate/worker" > "$candidate/link.log" 2>&1
python3 -B "$stage/check-short-link.py" "$base/worker" "$candidate/worker" "$stage/short-contiguous-native/region.bin" "$candidate/object-report.json" \
    --link-tools "$root/guarded-history-fill/check-link.py" --anchor-tools "$root/linear-history-refill/check-anchor.py" > "$candidate/link-check.json"
python3 -B "$stage/verify.py" "$fixtures" "$suite/silesia" "$mode" --mech > "$candidate/verified.log" 2>&1
python3 -B "$evidence/fixture-parity/measure.py" "$fixtures" "$stage/$mode-timing" --cycles 3 \
    --actor "candidate=$candidate/worker" --actor "prior=$stage/windows-and-full-match/worker" --actor libdeflate=./libdeflate \
    --focus prefix-natural-8192 prefix-natural-16384 prefix-natural-65535 prefix-natural-65537 \
    > "$stage/$mode-timing.log" 2>&1
