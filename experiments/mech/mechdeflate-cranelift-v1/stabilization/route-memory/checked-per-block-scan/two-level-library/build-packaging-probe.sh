#!/usr/bin/env bash
set -euo pipefail
stage=$(cd "$(dirname "$0")" && pwd)
deps="$stage/../release-test-target/release/deps"
pkg_deps="$stage/packaging-host-deps/target/release/deps"
export CARGO_MANIFEST_DIR="$PWD" CARGO_PKG_VERSION=0.3.5
rustc +nightly-2026-03-03 --edition 2024 -C strip=debuginfo \
  -L "dependency=$deps" -L "dependency=$stage" -L "dependency=$pkg_deps" \
  --extern "mech_gpu=$stage/libmech_gpu.rlib" \
  --extern "mech_build=$stage/libmech_build.rlib" \
  --extern "mech_core=$deps/libmech_core-3f09556dc3716cd3.rlib" \
  --extern "mech_engine=$deps/libmech_engine-aab75a1b7100ce56.rlib" \
  --extern "mech_syntax=$deps/libmech_syntax-235f3926eeaaf33c.rlib" \
  --extern "mech_runtime=$deps/libmech_runtime-03636a5dc2b3fe01.rlib" \
  --extern "serde_json=$deps/libserde_json-d4cbf430bef4d513.rlib" \
  --extern "sha2=$deps/libsha2-4c6cfab5afe1bbd3.rlib" \
  --extern "tempfile=$pkg_deps/libtempfile-35c23b24b7ac5482.rlib" \
  "$stage/packaging-probe.rs" -o "$stage/packaging-probe"
