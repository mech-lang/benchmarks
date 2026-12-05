#!/usr/bin/env bash
# Run from the pinned compiler checkout. The optional paths allow reuse of
# existing build and C11 link caches on the same machine.
set -euo pipefail

recipe_dir=$(cd "$(dirname "$0")" && pwd)
receipt=$(mktemp -d)
output="$receipt/checks"
mkdir "$output"
cp "$recipe_dir"/checks/encoder-before.* "$output"
cp "$recipe_dir"/{pins.json,sealed-v8-object-files.json} "$receipt"
printf '%s\n' "$receipt"
cd "${1:?compiler checkout path}"
: "${CARGO_TARGET_DIR:=$PWD/target}"
: "${CARGO_BUILD_JOBS:=1}"
export CARGO_TARGET_DIR CARGO_BUILD_JOBS
export RUST_TEST_THREADS=1
for key in $(env | sed -n 's/^\(MECH_[A-Z0-9_]*\)=.*/\1/p'); do
    if [[ "$key" != MECH_TEST_COMPACT_LINK_TARGET ]]; then
        unset "$key"
    fi
done
record() {
    local name=$1 exit_code=0
    shift
    { printf '%q ' "$@"; printf '\n'; } > "$output/$name.command"
    "$@" > "$output/$name.stdout" 2> "$output/$name.stderr" || exit_code=$?
    printf '%s\n' "$exit_code" > "$output/$name.exit"
    printf '%s %s\n' "$name" "$exit_code"
    return "$exit_code"
}

export MECH_TEST_COMPACT_SCAN_EXPORT="$output/v8-forms"
gpu=(+nightly-2026-03-03 test --release --locked --offline -p mech-gpu
     --no-default-features --features canonical-native-program)
record checked-nested-byte-table cargo "${gpu[@]}" --test canonical_artifact_program checked_nested_byte_table -- --nocapture
record normal-countdown cargo "${gpu[@]}" --test canonical_artifact_program compact_checked_countdown::
record normal-checked-entry cargo "${gpu[@]}" --lib compact::checked_entry
record normal-invocation cargo "${gpu[@]}" --lib compact_invocation
for name in checked-nested-byte-table normal-countdown normal-checked-entry normal-invocation; do
    cat "$output/$name.stderr" "$output/$name.stdout" > "$output/$name.log"
done
python3 "$recipe_dir/record-v8.py" "$MECH_TEST_COMPACT_SCAN_EXPORT" > "$receipt/v8-object-files.json"
unset MECH_TEST_COMPACT_SCAN_EXPORT MECH_TEST_COMPACT_LINK_TARGET

mech=(--release --locked --offline -p mech --no-default-features --features full_compiler,cranelift_build)
record snapshot cargo +nightly-2026-03-03 test "${mech[@]}" --lib limits_used_for_emission_and_publication_share_one_snapshot
record release-build cargo +nightly-2026-03-03 build "${mech[@]}" --bin mech
git show -s --format='%H %T' HEAD > "$output/release-revision.log"
record compiler-sha shasum -a 256 "$CARGO_TARGET_DIR/release/mech"
record release-inputs shasum -a 256 libraries/mechdeflate/{mechdeflate.mec,compiler.mcfg,native-compile-limits.json} libraries/mechdeflate/profiles/*.json
mkdir "$output/product"
record encoder-after "$CARGO_TARGET_DIR/release/mech" --no-config build libraries/mechdeflate/mechdeflate.mec \
    --backend cranelift --emit compact-library --compiler-config libraries/mechdeflate/compiler.mcfg \
    --native-compile-limits libraries/mechdeflate/native-compile-limits.json \
    --out "$output/product/mechdeflate-level12" || true
python3 - "$output/product" > "$output/encoder-output-paths.json" <<'PYTHON'
from pathlib import Path
import json
import sys

root = Path(sys.argv[1])
print(json.dumps({"stage": str(root), "requested": str(root / "mechdeflate-level12"),
                  "entries": sorted(str(path.relative_to(root)) for path in root.rglob("*"))}, indent=2))
PYTHON
python3 "$recipe_dir/verify-qualification.py" --receipt "$receipt" > "$receipt/qualification.json"
