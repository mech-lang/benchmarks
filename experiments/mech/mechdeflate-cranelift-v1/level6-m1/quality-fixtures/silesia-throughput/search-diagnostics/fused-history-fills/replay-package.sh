#!/bin/zsh
set -eu
stage=silesia-throughput/fused-history-fills
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1/quality-fixtures/silesia-throughput/search-diagnostics/fused-history-fills
out="$stage/unpacked-region"
mkdir "$out"
tar -xzf "$evidence/outlined-inputs.tar.gz" -C "$out"
python3 -B "$stage/outline-tail.py" --replay "$out/tail-only-outlined" > "$stage/replay-hashes.json"
cmp "$stage/tail-only-outlined/native/program.o" "$out/tail-only-outlined/native/program.o"
cmp "$stage/tail-only-outlined/worker" "$out/tail-only-outlined/worker"
cp "$stage/replay-hashes.json" "$evidence/replay-hashes.json"
cp "$stage/replay-package.sh" "$evidence/replay-package.sh"
