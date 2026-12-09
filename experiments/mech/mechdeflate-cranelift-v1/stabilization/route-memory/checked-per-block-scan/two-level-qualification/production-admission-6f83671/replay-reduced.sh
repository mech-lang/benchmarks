#!/bin/bash
# Build through the standard checked CLI and call the frozen archive from C11.
set -euo pipefail

mech=$1
cli=$2
output=$3
case_name=$4
here=$(cd "$(dirname "$0")" && pwd)
recipe=$(dirname "$here")
reducers="$recipe/header-resource-slice-a9e83d2/stored-writer"
library_dir="$mech/libraries/mechdeflate"
config="$library_dir/compiler.mcfg"
limits="$library_dir/native-compile-limits.json"

mkdir "$output"
case "$case_name" in
    scan)
        library=scan_work
        src="$output/$library.mec"
        python3 -B "$recipe/reduce-level12-scan-work.py" "$library_dir/mechdeflate.mec" "$src"
        consumer="$here/scan-consumer.c"
        flags=()
        ;;
    stored|literal)
        config="$recipe/../entry-composition/compiler.mcfg"
        if [[ "$case_name" == stored ]]; then
            library=stored_writer_frontier
            reducer="$reducers/reduce-stored-writer.py"
            flags=(-DREDUCED_STORED_ONLY)
        else
            library=literal_quad_writer_frontier
            reducer="$reducers/reduce-literal-quad-writer.py"
            flags=()
        fi
        src="$output/$library.mec"
        python3 -B "$reducer" "$mech" "$src"
        consumer="$here/writer-consumer.c"
        ;;
    *) printf 'Unknown reduced entry %s\n' "$case_name" >&2; exit 2 ;;
esac

git -C "$mech" show -s --format='%H %T' HEAD > "$output/compiler.revision"
shasum -a 256 "$cli" "$src" "$config" "$limits" > "$output/inputs.sha256"
argv=("$cli" --no-config build "$src" --backend cranelift --emit compact-library
      --compiler-config "$config" --native-compile-limits "$limits" --out "$output/package")
printf '%q ' "${argv[@]}" > "$output/build.command"
printf '\n' >> "$output/build.command"
result=0
"${argv[@]}" > "$output/build.stdout" 2> "$output/build.stderr" || result=$?
printf '%s\n' "$result" > "$output/build.exit"
test "$result" -eq 0

mkdir "$output/relocated"
mv "$output/package" "$output/relocated/package"
package="$output/relocated/package"
archive="$package/lib/lib$library.a"
python3 -B "$here/verify-reduced-package.py" "$package" "$cli" "$src" "$config" "$limits" "$library" > "$output/archive.sha256"
cc -std=c11 -O2 -Wall -Wextra -Werror ${flags[@]+"${flags[@]}"} -I"$package/include" \
    "$consumer" "$archive" -liconv -lresolv -lz "-Wl,-map,$output/consumer.map" -o "$output/consumer"
shasum -a 256 "$output/consumer" "$output/consumer.map" > "$output/consumer.sha256"
rg -F -q "lib$library.a" "$output/consumer.map"
test "$(shasum -a 256 "$archive" | cut -d ' ' -f1)" = "$(cat "$output/archive.sha256")"
result=0
"$output/consumer" > "$output/consumer.stdout" 2> "$output/consumer.stderr" || result=$?
printf '%s\n' "$result" > "$output/consumer.exit"
exit "$result"
