#!/usr/bin/env bash
set -eu -o pipefail
result="$1"
pkg='/private/tmp/mechdeflate-quick-20261211/standard-conditional-solver-backedge/standard-package/relocated/mechdeflate'
driver='/private/tmp/mechdeflate-quick-20261211/standard-conditional-solver-backedge/standard-package/public-drivers/fixture-public-abi.o'
reference='/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/mech/target/header-resource-results/public-reference-recovery/level6/inputs/reference'
cc -std=c11 -O2 -Wall -Wextra -Werror -I'/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/benchmarks/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/checked-per-block-scan/public-drivers' -I"$pkg/include" \
    '/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/benchmarks/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/checked-per-block-scan/two-level-qualification/compact-prepared-match-groups/replay/one-cpu.c' "$driver" "$reference/encoder.o" "$reference/libdeflate-alloc.o" \
    "$reference/libdeflate-arm.o" "$result/diagnostic.o" "$pkg/lib/libmechdeflate.a" \
    -liconv -lresolv "-Wl,-map,$result/link.map" -o "$result/one" > "$result/link.log" 2>&1
rg -F -q -- "$result/diagnostic.o" "$result/link.map"
if rg -F -q -- 'libmechdeflate.a(program.o)' "$result/link.map"; then
    exit 1
fi
shasum -a 256 "$result/diagnostic.o" "$result/one" > "$result/direct-inputs.sha256"
