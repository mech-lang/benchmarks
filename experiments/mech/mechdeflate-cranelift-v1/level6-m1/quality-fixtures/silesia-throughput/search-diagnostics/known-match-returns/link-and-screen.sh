#!/bin/zsh
set -eu
r=silesia-throughput
stage="$r/known-match-returns"
control="$r/search-return-checks/folded-cutoffs-checked"
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
layout="$r/hot-output-appends/hot-coalesced-count-update/object-report.json"
object_tools="$r/parser-spill-attribution/replay/replace-region.py"
anchor="$r/linear-history-refill/check-anchor.py"
link="$r/guarded-history-fill/check-link.py"
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
allocator="$suite/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
mode="$1"
shift
candidate="$stage/$mode"
python3 -B "$stage/rewrite-known-returns.py" "$control" "$control/native" "$r/search-limit-cache/fast-lazy-score/refill-native" \
    "$evidence/quality-fixtures/silesia-throughput/search-diagnostics/search-return-checks/summary.json" \
    "$layout" "$candidate" "$object_tools" "$link" "$anchor" "$stage/liveness.py" \
    "$r/literal-admission" "$@" > "$stage/$mode-transform.json"
/usr/bin/clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip fixture-host.o fixture-mech.a \
    "$candidate/program.o" "$allocator" -o "$candidate/worker" > "$candidate/link.log" 2>&1
python3 -B "$r/short-numeric-phase/check-shift-only.py" "$control" "$candidate" "$stage/$mode-transform.json" \
    "$layout" "$object_tools" "$anchor" "$link" > "$candidate/native-rewrite-check.json"
python3 -B "$stage/verify.py" "$suite/evidence/route-memory-tools/fixture-preparation/fixtures.json" \
    "$suite/silesia" "$mode" --mech > "$candidate/verified.log" 2>&1
python3 -B - "$stage" "$candidate/worker" <<'PY_CHECK'
from hashlib import file_digest
from pathlib import Path
import json, sys
stage, worker = map(Path, sys.argv[1:])
with worker.open("rb") as binary:
    identity = file_digest(binary, "sha256").hexdigest()
known = [p.parent.name for p in stage.glob("*-timing/pins.json")
         if json.loads(p.read_text())["actor_sha256"]["candidate"] == identity]
if known:
    raise SystemExit(f"Worker is already measured in {', '.join(sorted(known))}")
PY_CHECK
if [ "${MECH_KNOWN_RETURNS_BUILD_ONLY:-0}" = 1 ]; then
    exit 0
fi
python3 -B "$r/screen.py" "$evidence/fixture-parity/measure.py" "$suite/silesia" \
    "$control/worker" "$candidate/worker" ./libdeflate "$stage/$mode-timing" \
    --focus mozilla ooffice mr x-ray osdb sao webster > "$stage/$mode-timing.log" 2>&1
