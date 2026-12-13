#!/usr/bin/env bash
set -euo pipefail
root='/private/tmp/mechdeflate-quick-20261211'
trial="/private/tmp/mechdeflate-quick-20261211/standard-prefetch-with-four-record-tally"
source='/private/tmp/mechdeflate-quick-20261211/native-bit-extract-trial/source'
output="$trial/standard-package"
references='/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/mech/target/header-resource-results/public-reference-recovery'
drivers='/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/benchmarks/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/checked-per-block-scan/public-drivers'
replay='/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/benchmarks/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/checked-per-block-scan/two-level-qualification/compact-prepared-match-groups/replay'
oracle="$root/evidence/oracles"
comparator="$references/level6/inputs/reference"
export RUSTUP_TOOLCHAIN=nightly-2026-03-03
export CARGO_NET_OFFLINE=true
export CARGO_BUILD_JOBS=1
mkdir "$output"
cd "$source"
shasum -a 256 "$trial/mech" > "$output/compiler.sha256"
date -u > "$output/started"
if ! bash libraries/mechdeflate/build-two-level.sh "$trial/mech" "$output/built" >"$output/build.stdout" 2>"$output/build.stderr"; then
    tail -10 "$output/build.stderr" | cut -c1-340
    exit 1
fi
mkdir "$output/relocated"
mv "$output/built" "$output/relocated/mechdeflate"
pkg="$output/relocated/mechdeflate"
archive="$pkg/lib/libmechdeflate.a"
shasum -a 256 "$archive" > "$output/archive.sha256"
cat "$output/archive.sha256"
shasum -a 256 "$pkg/build/program.o" "$pkg/levels/6/program.o" > "$output/program-objects.sha256"


candidate=${1:?selected diagnostic output directory}
cmp "$pkg/build/program.o" "$candidate/diagnostic.o"
printf '%s\n' 'Level 12 object is byte-identical to the focused candidate.' > "$output/object-comparisons.txt"
date -u > "$output/packaged"
cat "$output/object-comparisons.txt"
