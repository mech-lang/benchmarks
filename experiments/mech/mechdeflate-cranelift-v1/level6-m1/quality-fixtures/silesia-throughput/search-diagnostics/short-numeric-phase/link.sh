#!/bin/zsh
set -eu
r=silesia-throughput
s="$r/short-numeric-phase"
hot="$r/hot-output-appends/hot-direct"
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
candidate="$s/windows-and-appends"
"$s/replay-short" compile "$s/mech_compact_numeric_56908_vector.clif" "$s/function-flags.txt" "$s/exact-replay"
cmp "$s/original-phase.bin" "$s/exact-replay/region.bin"
"$s/replay-short" compile "$s/short-windows.clif" "$s/function-flags.txt" "$s/short-windows-native"
mkdir "$candidate"
python3 -B "$s/patch-short-phase.py" "$hot/program.o" "$s/original-phase.bin" \
    "$s/short-windows-native/region.bin" "$candidate/program.o" \
    --object-tools "$r/parser-spill-attribution/replay/replace-region.py" > "$candidate/object-report.json"
/usr/bin/clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip fixture-host.o fixture-mech.a "$candidate/program.o" \
    "$suite/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o" \
    -o "$candidate/worker" > "$candidate/link.log" 2>&1
