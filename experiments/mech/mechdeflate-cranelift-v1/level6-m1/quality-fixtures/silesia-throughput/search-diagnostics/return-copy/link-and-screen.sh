#!/bin/zsh
set -eu
r=silesia-throughput
s="$r/short-numeric-phase"
stage="$r/return-copy"
h="$r/hot-output-appends"
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
mode="$1"
parser="$2"
parent="$3"
base="$h/$parser"
candidate="$stage/$mode"
allocator="$suite/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
/bin/zsh "$h/link-only.sh" "$parser"
mkdir "$candidate"
object_tools="$r/parser-spill-attribution/replay/replace-region.py"
link_tools="$r/guarded-history-fill/check-link.py"
anchor_tools="$r/linear-history-refill/check-anchor.py"
python3 -B "$s/patch-short-phase.py" "$base/program.o" "$s/original-phase.bin" \
    "$s/short-contiguous-native/region.bin" "$candidate/program.o" \
    --object-tools "$object_tools" > "$candidate/object-report.json"
/usr/bin/clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip fixture-host.o fixture-mech.a \
    "$candidate/program.o" "$allocator" -o "$candidate/worker" > "$candidate/link.log" 2>&1
python3 -B "$s/check-short-link.py" "$base/worker" "$candidate/worker" "$s/short-contiguous-native/region.bin" \
    "$candidate/object-report.json" --link-tools "$link_tools" --anchor-tools "$anchor_tools" > "$candidate/link-check.json"
python3 -B "$s/check-shift-only.py" "$parent" "$candidate" "$h/$parser-transform.json" "$base/object-report.json" \
    "$object_tools" "$anchor_tools" "$link_tools" > "$candidate/native-rewrite-check.json"
python3 -B "$stage/verify.py" "$suite/evidence/route-memory-tools/fixture-preparation/fixtures.json" \
    "$suite/silesia" "$mode" --mech > "$candidate/verified.log" 2>&1
python3 -B "$r/screen.py" "$evidence/fixture-parity/measure.py" "$suite/silesia" "$parent/worker" "$candidate/worker" \
    ./libdeflate "$stage/$mode-timing" --focus nci samba dickens reymont webster xml > "$stage/$mode-timing.log" 2>&1
