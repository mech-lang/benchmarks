#!/usr/bin/env bash
set -euo pipefail

recipe=$(cd "$(dirname "$0")" && pwd)
checkout=$(cd "${1:?Mech checkout}" && pwd)
compiler=${2:?standard release CLI}
results=${3:?fresh results directory}
config=${4:?minimal saved compiler configuration}
input="$checkout/hosts/gpu/tests/fixtures/native/production_row_join.mec"
limits="$checkout/libraries/mechdeflate/native-compile-limits.json"
mkdir "$results"
results=$(cd "$results" && pwd)

git -C "$checkout" show -s --format='%H %T' > "$results/compiler.revision"
shasum -a 256 "$compiler" "$input" "$config" "$limits" > "$results/inputs.sha256"
mkdir "$results/bytecode"
encoded="$results/bytecode/production_row_join.mecb"
"$compiler" --no-config build "$input" --emit bytecode --out "$encoded" \
    > "$results/bytecode.stdout" 2> "$results/bytecode.stderr"
run="$results/source"
mkdir "$run"
code=0
"$compiler" --no-config build "$input" --backend cranelift --emit compact-library \
    --compiler-config "$config" --native-compile-limits "$limits" --out "$run/build" \
    > "$run/build.stdout" 2> "$run/build.stderr" || code=$?
printf '%s\n' "$code" > "$run/build.exit"
test "$code" = 0
mkdir "$run/relocated"
mv "$run/build" "$run/relocated/package"
package="$run/relocated/package"
archive="$package/lib/libproduction_row_join.a"
shasum -a 256 "$archive" > "$run/archive.sha256"
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$package/include" "$recipe/consumer.c" \
    "$archive" -liconv -lresolv "-Wl,-map,$run/consumer.map" -o "$run/consumer" \
    > "$run/consumer-link.log" 2>&1
shasum -a 256 -c "$run/archive.sha256"
shasum -a 256 "$run/consumer" "$run/consumer.map" "$package/include/production_row_join.h" \
    "$package/manifest.json" "$package/checked-compiler-report.json" > "$run/consumers.sha256"
"$run/consumer" | tee "$run/consumer.log"
