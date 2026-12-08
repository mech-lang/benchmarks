#!/bin/zsh
set -eu
r=silesia-throughput
stage="$r/refill-gap-stores"
l="$r/linear-history-refill"
fixture_dir=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
allocator="$fixture_dir/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1
layout="$r/hot-output-appends/hot-coalesced-count-update/object-report.json"
control="$r/return-copy/coalesced-count-update"
object_tools="$r/parser-spill-attribution/replay/replace-region.py"
anchor_tools="$l/check-anchor.py"
link_tools="$r/guarded-history-fill/check-link.py"
schedule="${2:-ordered}"
mode="packed-$1"
if [[ "$schedule" != ordered ]]; then mode="packed-$1-$schedule"; fi
candidate="$stage/$mode"

python3 -B "$stage/pack-refill-gaps.py" "$1" "$control" "$l/walking-helper-native" "$layout" "$candidate" \
    "$object_tools" "$anchor_tools" "$link_tools" --schedule "$schedule" > "$stage/$mode-transform.json"
python3 -B "$r/search-exit-proof/witness-uniform-prefix.py" "$l/check-refill.py" "$r/guarded-history-fill/check-fill.py" \
    "$candidate/native" "$candidate/witness" > "$candidate/witness.log" 2>&1
/usr/bin/clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip fixture-host.o fixture-mech.a \
    "$candidate/program.o" "$allocator" -o "$candidate/worker" > "$candidate/link.log" 2>&1
python3 -B "$r/refill-kernel-registers/check-kernel-only.py" "$control/program.o" "$candidate/program.o" \
    "$control/worker" "$candidate/worker" "$candidate/native/region.bin" "$layout" "$candidate/kernel-layout.json" \
    "$anchor_tools" "$object_tools" "$link_tools" > "$candidate/kernel-check.json"
python3 -B "$stage/verify.py" "$fixture_dir/evidence/route-memory-tools/fixture-preparation/fixtures.json" \
    "$fixture_dir/silesia" "$mode" --mech > "$candidate/verified.log" 2>&1
python3 -B "$r/screen.py" "$evidence/fixture-parity/measure.py" "$fixture_dir/silesia" \
    "$control/worker" "$candidate/worker" ./libdeflate "$stage/$mode-timing" \
    --focus nci samba dickens reymont webster xml > "$stage/$mode-timing.log" 2>&1
