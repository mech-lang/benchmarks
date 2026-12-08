#!/bin/zsh
set -eu
r=silesia-throughput
s="$r/short-numeric-phase"
h="$r/hot-output-appends"
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
tool="$r/parser-spill-attribution/replay/target/release/mech-profiled-block-replay"
parent=hot-direct
mode=hot-full-match
coalesce="$r/word-output-stores/coalesce-output.py"
python3 -B "$s/full-match-first.py" "$h/$parent.clif" "$h/$parent-witness-map.json" "$h/$mode.clif" "$h/$mode-witness-map.json"     --coalesce "$coalesce" --reuse "$h/word-buffer-reuse.py" > "$h/$mode-transform.json"
"$tool" "$h/$mode.clif" "$h/$mode-unplaced" lower-inspect > "$h/$mode-inspect.log" 2>&1
python3 -B "$r/guarded-suffix-walk/project-layout.py" "$h/$parent-native/region.vcode" \
    "$h/$mode-unplaced/region.vcode" "$h/$parent-profile" "$h/$mode-transform.json" \
    "$h/$mode-profile" > "$h/$mode-placement.json"
"$tool" "$h/$mode.clif" "$h/$mode-native" lower-placed "$h/$mode-profile" > "$h/$mode-emit.log" 2>&1
python3 -B "$h/check-prefix.py" "$h/$mode-witness" --tool "$tool" --parser "$h/$mode.clif"     --borrow-map "$h/$mode-witness-map.json" --search-map "$r/search-hit-continuation/wide-transform.json" > "$h/$mode-witness.log" 2>&1
/bin/zsh "$h/link-only.sh" "$mode"
base="$h/$mode"
mode=windows-and-full-match
candidate="$s/$mode"
mkdir "$candidate"
python3 -B "$s/patch-short-phase.py" "$base/program.o" "$s/original-phase.bin" \
    "$s/short-windows-native/region.bin" "$candidate/program.o" \
    --object-tools "$r/parser-spill-attribution/replay/replace-region.py" > "$candidate/object-report.json"
/usr/bin/clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip fixture-host.o fixture-mech.a "$candidate/program.o" \
    "$suite/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o" \
    -o "$candidate/worker" > "$candidate/link.log" 2>&1
python3 -B "$s/check-short-link.py" "$base/worker" "$candidate/worker" "$s/short-windows-native/region.bin" "$candidate/object-report.json" \
    --link-tools "$r/guarded-history-fill/check-link.py" --anchor-tools "$r/linear-history-refill/check-anchor.py" > "$candidate/link-check.json"
python3 -B "$s/verify.py" "$suite/evidence/route-memory-tools/fixture-preparation/fixtures.json" \
    "$suite/silesia" "$mode" --mech > "$candidate/verified.log" 2>&1
python3 -B "$r/screen.py" "$evidence/fixture-parity/measure.py" "$suite/silesia" \
    "$s/windows-and-appends/worker" "$candidate/worker" ./libdeflate "$s/$mode-timing" \
    --focus reymont xml webster dickens > "$s/$mode-timing.log" 2>&1
