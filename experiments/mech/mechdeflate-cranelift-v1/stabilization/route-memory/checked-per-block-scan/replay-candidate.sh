#!/usr/bin/env bash
set -euo pipefail

recipe=$(cd "$(dirname "$0")" && pwd)
checkout=$(cd "${1:?path to the clean compiler checkout}" && pwd)
python3 "$recipe/verify-candidate.py" --checkout "$checkout"
cd "$checkout"

stage=$(mktemp -d)
printf 'Replay output %s\n' "$stage"
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$checkout/target}"
export CARGO_BUILD_JOBS="${CARGO_BUILD_JOBS:-1}"
export RUST_TEST_THREADS=1
for key in $(env | sed -n 's/^\(MECH_[A-Z0-9_]*\)=.*/\1/p'); do
    unset "$key"
done
cargo +nightly-2026-03-03 build --release --locked --offline -p mech \
  --no-default-features --features full_compiler,cranelift_build --bin mech > "$stage/compiler.log" 2>&1
compiler="$CARGO_TARGET_DIR/release/mech"
shasum -a 256 "$compiler" > "$stage/compiler.sha256"
python3 libraries/mechdeflate/assemble-level6.py > "$stage/mechdeflate_level6.mec"
python3 "$recipe/verify-candidate.py" --assembled-level6 "$stage/mechdeflate_level6.mec"
"$compiler" --no-config build libraries/mechdeflate/mechdeflate.mec \
  --backend cranelift --emit compact-library \
  --compiler-config libraries/mechdeflate/compiler.mcfg \
  --native-compile-limits libraries/mechdeflate/native-compile-limits.json \
  --out "$stage/level12" > "$stage/level12.stdout" 2> "$stage/level12.stderr" && r12=0 || r12=$?
"$compiler" --no-config build "$stage/mechdeflate_level6.mec" \
  --backend cranelift --emit compact-library \
  --compiler-config libraries/mechdeflate/level6.mcfg \
  --native-compile-limits "$recipe/level6/native-compile-limits.json" \
  --out "$stage/level6" > "$stage/level6.stdout" 2> "$stage/level6.stderr" && r6=0 || r6=$?
printf '%s\n' "$r12" > "$stage/level12.exit"
printf '%s\n' "$r6" > "$stage/level6.exit"
printf 'Checked library exits Level 12 %s and Level 6 %s\n' "$r12" "$r6"
test "$r12" = 0 && test "$r6" = 0
