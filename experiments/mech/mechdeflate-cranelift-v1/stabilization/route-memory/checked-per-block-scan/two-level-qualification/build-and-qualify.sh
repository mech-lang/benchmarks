#!/usr/bin/env bash
set -euo pipefail

compiler_checkout=$1
benchmark_checkout=$2
target=$3
run=$4
mkdir "$run"
compiler="$run/mech"
qualification="$benchmark_checkout/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/checked-per-block-scan/two-level-qualification"
library="$compiler_checkout/libraries/mechdeflate"
verification=$(cd "$(dirname "$0")" && pwd)
public_drivers="$qualification/../public-drivers"
cd "$compiler_checkout"

git show -s --format='%H %T' HEAD > "$run/compiler.revision"
test -z "$(git status --porcelain --untracked-files=all)"
python3 -B "$qualification/level6-final-source/verify-inputs.py" --checkout "$compiler_checkout"
rustc +nightly-2026-03-03 -vV > "$run/toolchain.txt"
uname -m >> "$run/toolchain.txt"
printf '%s\n' "$target" > "$run/cargo-target"
date -u '+%Y-%m-%dT%H:%M:%SZ' > "$run/standard-build.start"
build_status=0
CARGO_TARGET_DIR="$target" CARGO_BUILD_JOBS=1 cargo +nightly-2026-03-03 build --release --locked --offline \
    -p mech --no-default-features --features full_compiler,cranelift_build \
    --bin mech --message-format=json > "$run/standard-artifacts.jsonl" 2> "$run/standard-build.stderr" \
    || build_status=$?
date -u '+%Y-%m-%dT%H:%M:%SZ' > "$run/standard-build.end"
printf '%s\n' "$build_status" > "$run/standard-build.exit"
test "$build_status" = 0
cp "$target/release/mech" "$compiler"
shasum -a 256 "$compiler" > "$run/compiler.sha256"
printf 'Standard CLI compiled\n'

run_status() {
    local name=$1 status=0
    shift
    "$@" > "$run/$name.stdout" 2> "$run/$name.stderr" || status=$?
    printf '%s\n' "$status" > "$run/$name.exit"
    printf '%s exited %s\n' "$name" "$status"
    return "$status"
}

run_status frozen-replay bash "$qualification/replay-frontiers.sh" \
    "$compiler_checkout" "$compiler" "$run/production-builds" final-level6
for name in level6 level12 combined; do
    test "$(cat "$run/production-builds/$name.exit")" = 0
    test -d "$run/production-builds/$name/lib"
done
# The document path participates in lexical identities and constant order.
# The builder compares these bytes to a fresh assembly on each invocation.
run_status direct-package bash "$library/build-two-level.sh" "$compiler" "$run/two-level-package" \
    "$run/production-builds/mechdeflate_level6.mec"
mkdir "$run/relocated"
mv "$run/two-level-package" "$run/relocated/mechdeflate"
package="$run/relocated/mechdeflate"
archive="$package/lib/libmechdeflate.a"
archive_hash=$(shasum -a 256 "$archive" | cut -d ' ' -f 1)
printf '%s\n' "$archive_hash" > "$run/archive.sha256"
run_status package-verification python3 -B "$verification/verify-production-packages.py" \
    "$run/production-builds" "$compiler" "$package" --archive-sha256 "$archive_hash" --final-level6 --negative-checks
run_status consumer-link cc -std=c11 -O2 -Wall -Wextra -Werror \
    -I"$package/include" "$library/tests/production-consumer.c" "$archive" \
    -liconv -lresolv -lz "-Wl,-map,$run/production-consumer.map" -o "$run/production-consumer"
test "$(shasum -a 256 "$archive" | cut -d ' ' -f 1)" = "$archive_hash"
shasum -a 256 "$run/production-consumer" "$run/production-consumer.map" > "$run/production-consumer.sha256"
run_status production-consumer "$run/production-consumer"
run_status public-link bash "$public_drivers/link.sh" "$package" "$archive_hash" "$run/public-drivers"
