#!/usr/bin/env bash
set -euo pipefail
root=$1
build=$2
release=$3
ref=$4
drivers=$5
out=$6
stable=$root/byte-work/package
runtime=$root/runtime-carry/runtime-history.a
allocator=$root/runtime-carry/allocator.o
old6=$stable/levels/6/program.o
old12=$stable/build/program.o
new6=$build/level6/diagnostic.o
new12=$build/level12/diagnostic.o
mkdir "$out"
cmp "$old12" "$new12"
nm -u "$new6" > "$out/undefined.txt"
rg -q '_mech_compact_with_sliding_history$' "$out/undefined.txt"
rg -q '_mech_compact_sliding_history_fill$' "$out/undefined.txt"
shasum -a 256 "$new6" "$new12" "$old6" "$old12" "$runtime" "$allocator" > "$out/inputs.sha256"
inc=$stable/include
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$inc" -c "$drivers/fixture-public-abi.c" -o "$out/public-abi.o"
pin=$ref/level6/inputs/reference
# The diagnostic input stem is mechdeflate_level6. The package uses the
# ordinary mechdeflate_l6 module name. Resolve that label in the linker.
diagnostic_alias="-Wl,-alias,_mech_compact_mechdeflate_level6_v2,_mech_compact_mechdeflate_l6_v2"
for role in prior prepared; do
    if [ "$role" = prior ]; then program=$old6; else program=$new6; fi
    args=(-std=c11 -O2 -Wall -Wextra -Werror -I"$inc" -I"$drivers" "$root/one-cpu.c"
        "$out/public-abi.o" "$pin/encoder.o" "$pin/libdeflate-alloc.o" "$pin/libdeflate-arm.o"
        "$new12" "$program" "$allocator" "$runtime" -liconv -lresolv
        "-Wl,-map,$out/$role.map" -o "$out/$role")
    if [ "$role" = prepared ]; then args+=("$diagnostic_alias"); fi
    cc "${args[@]}" 2>"$out/$role.link"
done
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$inc" libraries/mechdeflate/tests/production-consumer.c \
    "$new12" "$new6" "$allocator" "$runtime" -liconv -lresolv -lz "$diagnostic_alias" \
    "-Wl,-map,$out/consumer.map" -o "$out/consumer" 2>"$out/consumer.link"
"$out/consumer" > "$out/consumer.stdout"
shasum -a 256 --quiet -c "$out/inputs.sha256"
for role in prior prepared; do
    python3 -B "$root/primed-cpu.py" "$release" "$ref" "$out/$role" "$out/$role-6-fixtures.json" 6 fixtures
done
for role in prepared prior; do
    python3 -B "$root/quick-cpu.py" "$release" "$ref" "$out/$role" "$out/$role-6-silesia.json" 6 silesia
done
python3 -B "$root/quick-cpu.py" "$release" "$ref" "$out/prepared" "$out/prepared-12.json" 12 fixtures silesia
shasum -a 256 --quiet -c "$out/inputs.sha256"
