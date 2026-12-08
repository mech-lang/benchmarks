#!/bin/zsh
set -eu
root=silesia-throughput
stage="$root/linear-history-refill"
prior="$root/position-search"
replay="$root/parser-spill-attribution/replay"
base="$root/parser-block-placement"
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
mode="$1"
mkdir "$stage/$mode"
appender="$prior/append-dispatch.py"
extra=()
if [[ "$mode" == kernel ]]; then
    appender="$stage/append-kernel.py"
    extra=("$stage/helper-native")
fi
if [[ "$mode" == walking ]]; then
    appender="$stage/append-kernel.py"
    extra=("$stage/walking-helper-native")
fi
python3 -B "$appender" "$base/placed/program.o" "$base/placed-native" \
    "$stage/$mode-native" "$prior/dispatch-native" "${extra[@]}" "$stage/$mode/program.o" \
    --object-tools "$replay/replace-region.py" > "$stage/$mode/object-report.json"
/usr/bin/clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip fixture-host.o fixture-mech.a "$stage/$mode/program.o" \
    "$suite/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o" \
    -o "$stage/$mode/worker" > "$stage/$mode/link.log" 2>&1
python3 -B "$stage/check-dispatch.py" "$base/placed/program.o" "$base/placed/worker" \
    "$stage/$mode/program.o" "$stage/$mode/worker" "$stage/$mode/object-report.json" \
    --object-tools "$replay/replace-region.py" --link-tools "$root/guarded-history-fill/check-link.py" > "$stage/$mode/address-check.json"
python3 -B "$stage/verify.py" "$suite/evidence/route-memory-tools/fixture-preparation/fixtures.json" \
    "$suite/silesia" "$mode" --mech > "$stage/$mode/verified.log" 2>&1
python3 -B "$root/screen.py" "$evidence/fixture-parity/measure.py" "$suite/silesia" \
    "$root/search-hit-continuation/wide/worker" "$stage/$mode/worker" ./libdeflate "$stage/$mode-timing" \
    --focus xml dickens reymont webster > "$stage/$mode-timing.log" 2>&1
