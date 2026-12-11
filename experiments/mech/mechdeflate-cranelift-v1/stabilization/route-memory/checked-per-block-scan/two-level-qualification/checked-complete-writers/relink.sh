#!/bin/bash
# Usage: bash relink.sh RELOCATED_MECHDEFLATE RELEASE_STAGING REFERENCE_RECOVERY PUBLIC_DRIVERS FRESH_OUTPUT
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
pkg=$1
release=$2
ref=$3
drivers=$4
out=$5
lib="$pkg/lib/libmechdeflate.a"
pins="$ref/level6/inputs/reference"
archive=$(cut -d' ' -f1 "$here/archive.sha256")
test "$(shasum -a 256 "$lib" |cut -d' ' -f1)" = "$archive"
mkdir "$out"
bash "$drivers/link.sh" "$pkg" "$archive" "$out/public-drivers"
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$drivers" -I"$pkg/include" \
  "$here/one-cpu.c" "$out/public-drivers/fixture-public-abi.o" "$pins/encoder.o" \
  "$pins/libdeflate-alloc.o" "$pins/libdeflate-arm.o" "$lib" -liconv -lresolv \
  "-Wl,-map,$out/quick.map" -o "$out/one"
for level in 6 12; do
  python3 -B "$here/quick-cpu.py" "$release" "$ref" "$out/one" "$out/quick$level.json" "$level" fixtures silesia
done
