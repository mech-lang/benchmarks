#!/usr/bin/env bash
set -euo pipefail
selected=$1
before="/private/tmp/mechdeflate-quick-20261211/standard-scoped-literal-tally/reference"
shasum -a 256 -c "$before/pins.sha256"
fixtures="/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/mech/target/header-resource-results/public-reference-recovery/level12-fixture-stage"
if cmp -s "$before/relocated/mechdeflate/build/program.o" "$selected/diagnostic.o"; then
    echo "The candidate is byte-identical to the measured archive"
    exit 3
fi
bash link-direct.sh "$selected"
bash link-fixture.sh "$selected"
bash wait-for-quiet.sh "$selected/host-load.log"
python3 -B compare-x-ray.py "/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/mech/target/header-resource-results/public-reference-recovery" "$before/one" "$selected/one" "$selected/paired-x-ray.json"
python3 -B measure-packages.py "$fixtures" "$before/public-drivers/level12-binding.json" \
    "$selected/fixture-binding.json" "$selected/focused-fixtures" \
    16384-distribution-change prefix-random-16384 prefix-natural-1024
