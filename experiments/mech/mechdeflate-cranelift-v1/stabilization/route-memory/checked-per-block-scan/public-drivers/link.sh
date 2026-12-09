#!/usr/bin/env bash
set -euo pipefail
recipe=$(cd "$(dirname "$0")" && pwd)
package=$(cd "${1:?path to the relocated two-level package}" && pwd)
want=${2:?frozen archive SHA-256}
out=${3:?new driver output directory}
mkdir "$out"
archive="$package/lib/libmechdeflate.a"
verify_archive() {
    test "$(shasum -a 256 "$archive" | cut -d ' ' -f 1)" = "$want"
}
verify_archive
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$package/include" \
  -c "$recipe/fixture-public-abi.c" -o "$out/fixture-public-abi.o"
cc -O2 -Wall -Wextra -Werror -I"$package/include" "$recipe/fixture-public-worker.m" \
  "$out/fixture-public-abi.o" "$archive" -framework Foundation -lz -liconv -lresolv \
  "-Wl,-map,$out/fixture-link-map.txt" -o "$out/fixture-worker"
verify_archive
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$package/include" "$recipe/silesia-public.c" \
  "$archive" -liconv -lresolv "-Wl,-map,$out/silesia-link-map.txt" -o "$out/silesia-worker"
verify_archive
shasum -a 256 "$archive" "$out/fixture-worker" "$out/silesia-worker" > "$out/linked-inputs.sha256"
