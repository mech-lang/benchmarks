#!/usr/bin/env bash
set -euo pipefail
root=$1
trial=$2
runtime=$3
archive=$4
release=$5
ref=$6
drivers=$7
out=$8
mkdir "$out"
old6="$archive/levels/6/program.o"
new6="$trial/level6/diagnostic.o"
level12="$archive/build/program.o"
allocator="$root/runtime-carry/allocator.o"
nm -u "$new6" > "$out/undefined.txt"
for symbol in with_prepared_matches apply_prepared_matches pin_prepared_matches; do
    rg -q "_mech_compact_$symbol$" "$out/undefined.txt"
done
shasum -a 256 "$old6" "$new6" "$level12" "$runtime" "$allocator" > "$out/inputs.sha256"
inc="$archive/include"
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$inc" \
    -c "$drivers/fixture-public-abi.c" -o "$out/public-abi.o"
pins="$ref/level6/inputs/reference"
alias="-Wl,-alias,_mech_compact_mechdeflate_level6_v2,_mech_compact_mechdeflate_l6_v2"
for variant in released grouped; do
    if [ "$variant" = released ]; then object=$old6; extra_alias=
    else object=$new6; extra_alias=$alias
    fi
    args=(-std=c11 -O2 -Wall -Wextra -Werror -I"$inc" -I"$drivers"
        "$root/one-cpu.c" "$out/public-abi.o" "$pins/encoder.o"
        "$pins/libdeflate-alloc.o" "$pins/libdeflate-arm.o"
        "$level12" "$object" "$allocator" "$runtime" -liconv -lresolv
        "-Wl,-map,$out/$variant.map" -o "$out/$variant")
    printf '%q ' cc "${args[@]}" ${extra_alias:+"$extra_alias"} > "$out/$variant.command"
    cc "${args[@]}" ${extra_alias:+"$extra_alias"} 2>"$out/$variant.link"
done
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$inc" libraries/mechdeflate/tests/production-consumer.c \
    "$level12" "$new6" "$allocator" "$runtime" -liconv -lresolv -lz "$alias" \
    "-Wl,-map,$out/consumer.map" -o "$out/consumer" 2>"$out/consumer.link"
"$out/consumer" > "$out/consumer.log"
python3 -B "$root/compare-prepared-public-silesia.py" "$ref" "$out/released" "$out/grouped" "$out/silesia.json"
shasum -a 256 -c "$out/inputs.sha256"
