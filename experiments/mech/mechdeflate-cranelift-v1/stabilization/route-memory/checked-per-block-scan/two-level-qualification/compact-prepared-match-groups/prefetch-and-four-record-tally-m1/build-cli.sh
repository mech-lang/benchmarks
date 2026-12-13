#!/usr/bin/env bash
set -euo pipefail
build_dir='/private/tmp/mechdeflate-quick-20261211/standard-prefetch-with-four-record-tally'
cd '/private/tmp/mechdeflate-quick-20261211/native-bit-extract-trial/source'
export CARGO_TARGET_DIR='/private/tmp/mechdeflate-quick-20261211/compact-match-groups-release/cargo'
export CARGO_BUILD_JOBS=1
date -u > "$build_dir/started"
cargo +nightly-2026-03-03 rustc --release --locked --offline -p mech \
    --no-default-features --features full_compiler,cranelift_build --bin mech \
    --config 'profile.release.package.mech-math.opt-level=1' \
    --config 'profile.release.package.mech-math.codegen-units=64' \
    --config 'profile.release.package.mech-gpu.opt-level=1' \
    --config 'profile.release.package.mech-gpu.codegen-units=64' \
    --message-format=json-render-diagnostics -- -C strip=none -C link-arg=-Wl,-S > "$build_dir/compiler.jsonl" 2> "$build_dir/compiler.log"
date -u > "$build_dir/finished"
cp -c "$CARGO_TARGET_DIR/release/mech" "$build_dir/mech"
"$build_dir/mech" --version
shasum -a 256 "$build_dir/mech" > "$build_dir/compiler.sha256"
