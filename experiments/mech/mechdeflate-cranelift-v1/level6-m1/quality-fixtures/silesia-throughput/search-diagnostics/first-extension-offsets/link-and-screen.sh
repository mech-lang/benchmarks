#!/bin/zsh
set -eu
r=silesia-throughput
s="$r/first-extension-offsets"
anchor="$r/linear-history-refill"
base="$r/parser-block-placement"
p="$r/position-search"
g="$r/guarded-history-fill"
replay="$r/parser-spill-attribution/replay"
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
mode="$1"
control="$r/match-result-branches/word-stores/worker"
mkdir "$s/$mode"
python3 -B "$anchor/append-kernel.py" "$base/placed/program.o" "$base/placed-native" \
    "$s/$mode-native" "$p/dispatch-native" "$anchor/walking-helper-native" "$s/$mode/program.o" \
    --object-tools "$replay/replace-region.py" --anchor "$s/qualified-layout.json" > "$s/$mode/object-report.json"
/usr/bin/clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip fixture-host.o fixture-mech.a "$s/$mode/program.o" \
    "$suite/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o" \
    -o "$s/$mode/worker" > "$s/$mode/link.log" 2>&1
python3 -B "$anchor/check-dispatch.py" "$base/placed/program.o" "$base/placed/worker" \
    "$s/$mode/program.o" "$s/$mode/worker" "$s/$mode/object-report.json" \
    --object-tools "$replay/replace-region.py" --link-tools "$g/check-link.py" > "$s/$mode/address-check.json"
python3 -B "$anchor/check-anchor.py" "$control" "$s/$mode/worker" "$p/dispatch-native/region.bin" \
    --link-tools "$g/check-link.py" > "$s/$mode/anchor-check.json"
python3 -B "$s/verify.py" "$suite/evidence/route-memory-tools/fixture-preparation/fixtures.json" \
    "$suite/silesia" "$mode" --mech > "$s/$mode/verified.log" 2>&1
python3 -B "$r/screen.py" "$evidence/fixture-parity/measure.py" "$suite/silesia" \
    "$control" "$s/$mode/worker" ./libdeflate "$s/$mode-timing" \
    --focus reymont xml webster dickens > "$s/$mode-timing.log" 2>&1
