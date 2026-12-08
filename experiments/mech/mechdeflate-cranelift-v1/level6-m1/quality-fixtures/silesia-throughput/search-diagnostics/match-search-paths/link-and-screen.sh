#!/bin/zsh
set -eu
r=silesia-throughput
stage="$r/match-search-paths"
h="$r/hot-output-appends"
l="$r/linear-history-refill"
g="$r/guarded-history-fill"
layout="$h/hot-coalesced-count-update/object-report.json"
control="$r/refill-gap-stores/packed-32"
object_tools="$r/parser-spill-attribution/replay/replace-region.py"
link_tools="$g/check-link.py"
anchor_tools="$l/check-anchor.py"
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
allocator="$suite/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
mode="$1"
shift
candidate="$stage/$mode"
python3 -B "$stage/rewrite-search.py" "$control" "$r/return-copy/coalesced-count-update/native" \
    "$evidence/quality-fixtures/silesia-throughput/search-diagnostics/refill-gap-stores/summary.json" \
    "$h/hot-both-full-probes.clif" "$layout" "$candidate" "$object_tools" "$link_tools" \
    "$r/search-exit-proof/combine-native-miss-checks.py" "$@" > "$stage/$mode-transform.json"
/usr/bin/clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip fixture-host.o fixture-mech.a \
    "$candidate/program.o" "$allocator" -o "$candidate/worker" > "$candidate/link.log" 2>&1
python3 -B "$r/short-numeric-phase/check-shift-only.py" "$control" "$candidate" "$stage/$mode-transform.json" \
    "$layout" "$object_tools" "$anchor_tools" "$link_tools" > "$candidate/native-rewrite-check.json"
python3 -B "$stage/verify.py" "$suite/evidence/route-memory-tools/fixture-preparation/fixtures.json" \
    "$suite/silesia" "$mode" --mech > "$candidate/verified.log" 2>&1
python3 -B - "$stage" "$candidate/worker" <<'PY_CHECK'
from hashlib import file_digest
from pathlib import Path
import json
import sys
stage, worker = map(Path, sys.argv[1:])
with worker.open("rb") as binary:
    identity = file_digest(binary, "sha256").hexdigest()
existing = [path.parent.name for path in stage.glob("*-timing/pins.json")
            if json.loads(path.read_text())["actor_sha256"]["candidate"] == identity]
if existing:
    raise SystemExit(f"Worker is already measured in {', '.join(sorted(existing))}")
PY_CHECK
python3 -B "$r/screen.py" "$evidence/fixture-parity/measure.py" "$suite/silesia" \
    "$control/worker" "$candidate/worker" ./libdeflate "$stage/$mode-timing" \
    --focus nci samba dickens reymont webster xml > "$stage/$mode-timing.log" 2>&1
