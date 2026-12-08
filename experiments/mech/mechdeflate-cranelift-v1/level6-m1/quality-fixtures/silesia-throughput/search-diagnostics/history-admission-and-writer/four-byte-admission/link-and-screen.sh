#!/bin/zsh
set -eu
root=silesia-throughput
stage="$root/four-byte-admission"
mode="$1"
candidate="$stage/$mode"
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
allocator="$suite/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
layout="$root/hot-output-appends/hot-coalesced-count-update/object-report.json"
objects="$root/parser-spill-attribution/replay/replace-region.py"
anchor="$root/linear-history-refill/check-anchor.py"
link="$root/guarded-history-fill/check-link.py"
control="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["artifact"])' "$stage/starting-qualification.json")"

python3 -B "$stage/rewrite.py" "$mode" > "$stage/$mode-transform.json"
/usr/bin/clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip fixture-host.o fixture-mech.a \
    "$candidate/program.o" "$allocator" -o "$candidate/worker" > "$candidate/link.log" 2>&1
python3 -B "$root/short-numeric-phase/check-shift-only.py" "$control" "$candidate" "$stage/$mode-transform.json" \
    "$layout" "$objects" "$anchor" "$link" > "$candidate/native-rewrite-check.json"
python3 -B "$stage/verify.py" "$suite/evidence/route-memory-tools/fixture-preparation/fixtures.json" \
    "$suite/silesia" "$mode" --mech > "$candidate/verified.log" 2>&1
if [ "${MECH_SEARCH_BUILD_ONLY:-0}" = 1 ]; then
    exit 0
fi
python3 -B "$root/screen.py" "$evidence/fixture-parity/measure.py" "$suite/silesia" \
    "$control/worker" "$candidate/worker" ./libdeflate "$stage/$mode-timing" \
    --focus mozilla mr ooffice osdb sao webster x-ray > "$stage/$mode-timing.log" 2>&1
