#!/bin/zsh
set -eu
stage=silesia-throughput/uniform-index-groups
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1/quality-fixtures/silesia-throughput/search-diagnostics/uniform-index-groups
out="$stage/unpacked-region"
mkdir "$out"
tar -xzf "$evidence/outlined-inputs.tar.gz" -C "$out"
python3 -B "$stage/outline-uniform.py" --replay "$out/uniform-seven-outlined" > "$stage/replay-hashes.json"
cmp "$stage/uniform-seven-outlined/native/program.o" "$out/uniform-seven-outlined/native/program.o"
cmp "$stage/uniform-seven-outlined/worker" "$out/uniform-seven-outlined/worker"
cp "$stage/replay-hashes.json" "$evidence/replay-hashes.json"
cp "$stage/replay-package.sh" "$evidence/replay-package.sh"
