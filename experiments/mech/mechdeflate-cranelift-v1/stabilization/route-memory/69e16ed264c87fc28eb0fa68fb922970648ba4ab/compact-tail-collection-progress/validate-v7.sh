#!/bin/bash
set -eu
root=$(cd "$(dirname "$0")" && pwd)
cd "$root/compiler"
unset MECH_INLINE_OWNER_RECORDS MECH_COMPACT_BRANCH_ON_ZERO MECH_TERMINAL_BYTE_APPENDS CARGO_TARGET_AARCH64_APPLE_DARWIN_RUNNER
export CARGO_BUILD_JOBS=1 CARGO_TARGET_DIR="$root/target"
export TESTED_COMPILER_SHA TESTED_COMPILER_TREE
TESTED_COMPILER_SHA=$(git rev-parse HEAD)
TESTED_COMPILER_TREE=$(git rev-parse 'HEAD^{tree}')
export MECH_TEST_COMPACT_LINK_TARGET="$root/v7-link-target"
source_tree=experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/f3ab0ccbb402597633208416d750ac2639397c92/compact-collection-composition
checks="$root/v7-receipts/checks"
qual="$root/v7-receipts"
original="$root/benchmarks/$source_tree"
candidate="$root/v7-reemitted"
mkdir -p "$candidate" "$checks"
common=(+nightly-2026-03-03 test --release --locked --offline -p mech-gpu --no-default-features --features canonical-native-program)

run() {
    local name=$1 code=0
    shift
    printf '%q ' "$@" > "$checks/$name.command"
    printf '\n' >> "$checks/$name.command"
    "$@" > "$checks/$name.log" 2>&1 || code=$?
    printf '%s\n' "$code" > "$checks/$name.exit"
    printf '%s %s\n' "$name" "$code"
    return "$code"
}
run integration-build cargo "${common[@]}" --test canonical_artifact_program --no-run
bin=$(sed -nE 's/.*Executable tests\/canonical_artifact_program.rs \((.*)\)/\1/p' "$checks/integration-build.log")
test -x "$bin"

names=(
    compact_checked_invocation::linked_source_and_decoded_checked_calls
    compact_checked_iteration::linked_stored_and_framing_programs
    compact_checked_destinations::linked_generic_and_stored_destinations
    compact_checked_collections::linked_byte_maps_filters_and_ranges
    compact_checked_typed_collections::linked_unsigned_rows_from_source_and_decoded_bytecode
    compact_checked_composition::linked_compositions_from_source_and_decoded_bytecode
)
parents=(OBJECTS ITERATION_OBJECTS DESTINATION_OBJECTS COLLECTION_OBJECTS TYPED_COLLECTION_OBJECTS COMPOSITION_OBJECTS)
exports=(EXPORT ITERATION_EXPORT DESTINATIONS_EXPORT COLLECTIONS_EXPORT TYPED_COLLECTIONS_EXPORT COMPOSITION_EXPORT)
run verify-retained python3 "$root/v7-compatibility.py" "$original" "$candidate" "$qual" verify
for index in "${!names[@]}"; do
    version=$((index + 1))
    run "retained-v$version" env MECH_TEST_COMPACT_RETAINED_ONLY=1 MECH_PARENT_RECORD="$original" \
        MECH_TEST_COMPACT_PARENT_"${parents[$index]}"="$original/artifacts/candidate-v$version" \
        MECH_TEST_COMPACT_CORRECTED_COMPOSITION_SCHEDULE="$qual/corrected-parent-v6" \
        "$bin" "${names[$index]}" --exact --test-threads=1 --nocapture
done
for index in "${!names[@]}"; do
    version=$((index + 1))
    run "reemitted-v$version" env MECH_TEST_COMPACT_"${exports[$index]}"="$candidate/candidate-v$version" \
        "$bin" "${names[$index]}" --exact --test-threads=1 --nocapture
done
run compare-reemitted python3 "$root/v7-compatibility.py" "$original" "$candidate" "$qual" compare

run countdown-linked env MECH_PARENT_RECORD="$original" MECH_TEST_COMPACT_PARENT_TYPED_COLLECTION_OBJECTS="$original/artifacts/candidate-v5" \
    MECH_TEST_COMPACT_COUNTDOWN_EXPORT="$qual/v7" "$bin" compact_checked_countdown --test-threads=1 --nocapture
run composition-refusals "$bin" compact_checked_composition::rejects_dependent_sources_and_returned_child_rows --exact --test-threads=1 --nocapture
run inventory env MECH_TEST_COMPACT_INVENTORY="$qual/encoder-admission-inventory.json" "$bin" \
    compact_checked_destinations::inventory::full_encoder_canonical_admission_inventory --exact --test-threads=1 --nocapture
run checked-entry cargo "${common[@]}" --lib checked_entry -- --test-threads=1 --nocapture
run public-invocation cargo "${common[@]}" --lib compact_invocation -- --test-threads=1 --nocapture
run runtime-only env CARGO_TARGET_DIR="$root/v7-link-target" RUSTFLAGS="-D warnings" cargo +nightly-2026-03-03 check --locked --offline -p mech-gpu --no-default-features --features canonical-native-program-runtime --lib
run diff git diff --check d2a2d39741ee2ce98a9416c859305e7b7b463746 HEAD
run layout python3 -B scripts/check-rust-module-layout.py
run codegen python3 -B scripts/check-native-codegen-contract.py
run unsafe bash scripts/check-unsafe-boundaries.sh
