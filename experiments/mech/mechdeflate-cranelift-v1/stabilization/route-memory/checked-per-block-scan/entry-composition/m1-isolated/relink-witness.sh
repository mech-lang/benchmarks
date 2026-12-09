#!/usr/bin/env bash
set -euo pipefail

recipe=$(cd "$(dirname "$0")" && pwd)
control=$(cd "${1:?path to the extracted stored-block MechDeflate package}" && pwd)
control_hash=$(shasum -a 256 "$control/lib/libmechdeflate.a" | cut -d ' ' -f 1)
test "$control_hash" = c3887b0edfd4e06055c78aa041bffeb1ed93a9b559d8284c1ca085abc61334eb
work=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["fixed_work"])' "$recipe/closed-witness-contract.json")
out=$(mktemp -d)
mkdir -p "$out"/{include,lib}
cp "$control/include/mechdeflate.h" "$out/include/"
cp "$control/lib/libmechdeflate.a" "$out/lib/"
cp "$recipe/program.o" "$recipe/consumer.c" "$out/"
cd "$out"
ar -r lib/libmechdeflate.a program.o
ar -p lib/libmechdeflate.a program.o | cmp program.o -
shasum -a 256 lib/libmechdeflate.a
cc -std=c11 -O2 -Wall -Wextra -Werror -D"FIXED_WORK=$work" -Iinclude consumer.c \
  lib/libmechdeflate.a -Wl,-map,link-map.txt -liconv -lresolv -o consumer
./consumer
printf 'Relocated witness and link map in %s\n' "$out"
