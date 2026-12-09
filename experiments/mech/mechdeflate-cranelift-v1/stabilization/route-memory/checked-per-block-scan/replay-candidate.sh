#!/usr/bin/env bash
set -euo pipefail

recipe=$(cd "$(dirname "$0")" && pwd)
checkout=$(cd "${1:?path to the clean compiler checkout}" && pwd)
mode=${2:-checkpoint}
verification=(--checkout "$checkout")
case "$mode" in
    checkpoint) ;;
    successor) verification+=(--successor) ;;
    emit-witness|emit) verification+=(--frozen-inputs-only) ;;
    *) printf 'Mode must be checkpoint, successor, emit-witness, or emit\n' >&2; exit 2 ;;
esac
python3 "$recipe/verify-candidate.py" "${verification[@]}"
cd "$checkout"

stage=$(mktemp -d)
printf 'Replay output %s\n' "$stage"
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$checkout/target}"
export CARGO_BUILD_JOBS=1
for key in $(env | sed -n 's/^\(MECH_[A-Z0-9_]*\)=.*/\1/p'); do
    unset "$key"
done
(
    git rev-parse HEAD 'HEAD^{tree}'
    uname -m
    sw_vers
    rustc +nightly-2026-03-03 --version --verbose
    mkdir -p "$CARGO_TARGET_DIR"
    df -h "$CARGO_TARGET_DIR"
    printf 'CARGO_TARGET_DIR=%s\nCARGO_BUILD_JOBS=%s\n' "$CARGO_TARGET_DIR" "$CARGO_BUILD_JOBS"
    printf '%s\n' 'cargo +nightly-2026-03-03 build --release --locked --offline -p mech --no-default-features --features full_compiler,cranelift_build --bin mech'
) > "$stage/compiler.inputs"
rc=0
cargo +nightly-2026-03-03 build --release --locked --offline -p mech \
  --no-default-features --features full_compiler,cranelift_build --bin mech \
  > "$stage/compiler.stdout" 2> "$stage/compiler.stderr" || rc=$?
printf '%s\n' "$rc" > "$stage/compiler.exit"
df -h "$CARGO_TARGET_DIR" > "$stage/compiler.disk-after"
if ((rc)); then exit "$rc"; fi
compiler="$CARGO_TARGET_DIR/release/mech"
shasum -a 256 "$compiler" > "$stage/compiler.sha256"

run() {
    local case_name=$1 source=$2 config=$3 limits=$4 code=0
    shasum -a 256 "$source" "$config" "$limits" > "$stage/$case_name.inputs.sha256"
    "$compiler" --no-config build "$source" \
      --backend cranelift --emit compact-library \
      --compiler-config "$config" --native-compile-limits "$limits" \
      --out "$stage/$case_name" > "$stage/$case_name.stdout" 2> "$stage/$case_name.stderr" || code=$?
    printf '%s\n' "$code" > "$stage/$case_name.exit"
    printf '%s exit %s\n' "$case_name" "$code"
}

run witness "$recipe/entry-composition/entry_composition.mec" \
  "$recipe/entry-composition/compiler.mcfg" libraries/mechdeflate/native-compile-limits.json
if [[ "$mode" != emit-witness ]]; then
    python3 libraries/mechdeflate/assemble-level6.py > "$stage/mechdeflate_level6.mec"
    python3 "$recipe/verify-candidate.py" --assembled-level6 "$stage/mechdeflate_level6.mec"
    run level12 libraries/mechdeflate/mechdeflate.mec libraries/mechdeflate/compiler.mcfg \
      libraries/mechdeflate/native-compile-limits.json
    run level6 "$stage/mechdeflate_level6.mec" libraries/mechdeflate/level6.mcfg \
      "$recipe/level6/native-compile-limits.json"
fi

if [[ "$mode" == successor ]]; then
    combined=0
    bash libraries/mechdeflate/build-two-level.sh "$compiler" "$stage/combined" \
      > "$stage/combined.stdout" 2> "$stage/combined.stderr" || combined=$?
    printf '%s\n' "$combined" > "$stage/combined.exit"
fi

case "$mode" in
    successor)
        python3 "$recipe/verify-candidate.py" "${verification[@]}" --fresh "$stage"
        ;;
    checkpoint)
        python3 "$recipe/verify-candidate.py" --checkout "$checkout" --fresh "$stage"
        ;;
    emit-witness)
        test "$(cat "$stage/witness.exit")" = 0
        mv "$stage/witness" "$stage/relocated-witness"
        cd "$stage"
        sed -e 's/mechdeflate\.h/entry_composition.h/g' \
            -e 's/mechdeflate_/entry_composition_/g' \
            -e 's/MECHDEFLATE_/ENTRY_COMPOSITION_/g' \
            "$recipe/entry-composition/m1-isolated/consumer.c" > witness-consumer.c
        work=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["module"]["fixed_work"])' \
            relocated-witness/manifest.json)
        shasum -a 256 relocated-witness/lib/libentry_composition.a > witness-archive.sha256
        cc -std=c11 -O2 -Wall -Wextra -Werror -D"FIXED_WORK=$work" \
            -Irelocated-witness/include witness-consumer.c \
            relocated-witness/lib/libentry_composition.a -Wl,-map,witness-link-map.txt \
            -liconv -lresolv -o witness-consumer > witness-link.log 2>&1
        ./witness-consumer | tee witness-consumer.log
        ;;
    emit)
        for name in witness level6 level12; do
            test "$(cat "$stage/$name.exit")" = 0
        done
        ;;
esac
