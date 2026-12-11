#!/usr/bin/env bash
set -euo pipefail

recipe=$(cd "$(dirname "$0")" && pwd)
checkout=$(cd "${1:?path to the clean compiler checkout}" && pwd)
compiler_input=${2:?path to the standard release executable}
compiler=$(cd "$(dirname "$compiler_input")" && pwd)/$(basename "$compiler_input")
out=${3:?new directory for the replay results}
mode=${4:-capture}
case "$mode" in
    capture|alphabet-witness|final-level6) ;;
    checkpoint-52fa386)
        python3 -B "$recipe/verify-tree-scan-checkpoint.py" --checkout "$checkout" --compiler "$compiler"
        ;;
    *) printf 'Unknown replay mode %s\n' "$mode" >&2; exit 2 ;;
esac
mkdir "$out"
out=$(cd "$out" && pwd)
if [[ "$mode" == final-level6 ]]; then
    input_check=(python3 -B "$recipe/level6-final-source/verify-inputs.py" --checkout "$checkout")
    "${input_check[@]}"
else
    input_check=(python3 -B "$recipe/../verify-candidate.py")
    "${input_check[@]}" --checkout "$checkout" --frozen-inputs-only
fi
cd "$checkout"

git show -s --format='%H %T' HEAD > "$out/compiler.revision"
shasum -a 256 "$compiler" > "$out/compiler.sha256"
python3 libraries/mechdeflate/assemble-level6.py > "$out/mechdeflate_level6.mec"
"${input_check[@]}" --assembled-level6 "$out/mechdeflate_level6.mec"

run() {
    local name=$1 code=0
    shift
    "$@" > "$out/$name.stdout" 2> "$out/$name.stderr" || code=$?
    printf '%s\n' "$code" > "$out/$name.exit"
    printf '%s exit %s\n' "$name" "$code"
}

build() {
    local name=$1 source=$2 config=$3 limits=$4
    shasum -a 256 "$source" "$config" "$limits" > "$out/$name.inputs.sha256"
    run "$name" "$compiler" --no-config build "$source" --backend cranelift \
      --emit compact-library --compiler-config "$config" --native-compile-limits "$limits" \
      --out "$out/$name"
}

build level6 "$out/mechdeflate_level6.mec" libraries/mechdeflate/level6.mcfg \
  libraries/mechdeflate/level6-native-compile-limits.json
build level12 libraries/mechdeflate/mechdeflate.mec libraries/mechdeflate/compiler.mcfg \
  libraries/mechdeflate/native-compile-limits.json
if [[ "$mode" == final-level6 ]]; then
    run combined bash libraries/mechdeflate/build-two-level.sh "$compiler" "$out/combined" "$out/mechdeflate_level6.mec"
else
    run combined bash libraries/mechdeflate/build-two-level.sh "$compiler" "$out/combined"
fi

if [[ "$mode" != capture ]]; then
    python3 - "$recipe/huffman_tree_frontier.mec" "$out/huffman_tree_frontier.mec" <<'PY_FRONTIER'
from pathlib import Path
import sys

witness, path = map(Path, sys.argv[1:])
encoder = Path("libraries/mechdeflate/mechdeflate.mec").read_text()
definitions, _ = encoder.rsplit("\ndeflate-compress-into(input<[u8]>, output<[u8]>)", 1)
path.write_text(definitions + "\n" + witness.read_text())
PY_FRONTIER
    build tree "$out/huffman_tree_frontier.mec" "$recipe/../entry-composition/compiler.mcfg" \
      libraries/mechdeflate/native-compile-limits.json
    build alphabet hosts/gpu/tests/fixtures/native/alphabet_phase_witness.mec \
      "$recipe/../entry-composition/compiler.mcfg" libraries/mechdeflate/native-compile-limits.json
    test "$(cat "$out/alphabet.exit")" = 0
    relocated=$(mktemp -d)
    mv "$out/alphabet" "$relocated/package"
    archive="$relocated/package/lib/libalphabet_phase_witness.a"
    shasum -a 256 "$archive" > "$out/alphabet-archive.sha256"
    cc -std=c11 -O2 -Wall -Wextra -Werror -I"$relocated/package/include" \
      "$recipe/alphabet-consumer.c" "$archive" "-Wl,-map,$out/alphabet-link-map.txt" \
      -liconv -lresolv -o "$relocated/consumer" > "$out/alphabet-link.log" 2>&1
    "$relocated/consumer" | tee "$out/alphabet-consumer.log"
    cp "$relocated/package/manifest.json" "$out/alphabet-manifest.json"
    cp "$relocated/package/checked-compiler-report.json" "$out/alphabet-report.json"
fi

if [[ "$mode" == checkpoint-52fa386 ]]; then
    python3 -B "$recipe/verify-tree-scan-checkpoint.py" --fresh "$out" --negative-checks
fi
