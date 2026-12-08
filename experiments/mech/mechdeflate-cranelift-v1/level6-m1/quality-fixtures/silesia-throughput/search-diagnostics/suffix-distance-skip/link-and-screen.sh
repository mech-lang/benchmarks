#!/bin/zsh
set -eu
root=silesia-throughput
stage="$root/suffix-distance-skip"
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
mode="$1"
shift
candidate="$stage/$mode"
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
allocator="$suite/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
layout="$root/hot-output-appends/hot-coalesced-count-update/object-report.json"
objects="$root/parser-spill-attribution/replay/replace-region.py"
anchor="$root/linear-history-refill/check-anchor.py"
link="$root/guarded-history-fill/check-link.py"
starting="$stage/starting-qualification.json"
control="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["artifact"])' "$starting")"
refill="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["refill_native"])' "$starting")"
pins="$evidence/quality-fixtures/silesia-throughput/search-diagnostics/retained-match-search/summary.json"

python3 -B "$stage/rewrite-suffix-distance.py" "$control" "$control/native" "$refill" \
    "$pins" "$layout" "$candidate" "$objects" "$link" "$anchor" "$root/skip-match-work/liveness.py" \
    "$root/literal-admission" "$@" > "$stage/$mode-transform.json"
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
    --focus mozilla ooffice mr x-ray osdb sao webster > "$stage/$mode-timing.log" 2>&1
