#!/bin/bash
set -euo pipefail
stage=$(cd "$(dirname "$0")" && pwd)
deps="$stage/../release-test-target/release/deps"
set -x
rustc +nightly-2026-03-03 --edition 2024 -O -C strip=debuginfo \
  -L "dependency=$deps" -L "dependency=$stage" \
  --extern "mech_gpu=$stage/libmech_gpu.rlib" \
  --extern "mech_core=$deps/libmech_core-3f09556dc3716cd3.rlib" \
  --extern "mech_engine=$deps/libmech_engine-aab75a1b7100ce56.rlib" \
  --extern "mech_syntax=$deps/libmech_syntax-235f3926eeaaf33c.rlib" \
  --extern "mech_runtime=$deps/libmech_runtime-03636a5dc2b3fe01.rlib" \
  --extern "serde_json=$deps/libserde_json-d4cbf430bef4d513.rlib" \
  "$stage/checked-release-probe.rs" -o "$stage/checked-release-probe"
shasum -a 256 "$stage/checked-release-probe" > "$stage/isolated-probe.sha256"
