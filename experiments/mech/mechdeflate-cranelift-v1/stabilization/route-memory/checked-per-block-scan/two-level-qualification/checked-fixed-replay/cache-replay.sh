#!/usr/bin/env bash
# Run from the evidence directory. Use a fresh output directory.
set -euo pipefail
s=$(pwd)
p=$1     # Absolute path of the unpacked checked-work-sums package
release=$2  # Standard release oracle with level6-full/verified.json
reference=$3 # Restored public reference tree with local fixture paths
checkout=$4 # Pinned compiler checkout
t=$5        # New absolute output directory
drv=$(cd ../../public-drivers && pwd)
ref=$reference/level6/inputs/reference
test "$(git -C "$checkout" rev-parse HEAD)" = ac3dea0337381ef86950e9ea2b54c58ccf84f0bd
test "$(shasum -a 256 "$p/lib/libmechdeflate.a" |cut -d" " -f1)" = 13b206eab891720ae08364d97696cbbb883b0cbc981b7cc0e57786b3b0c79f52
mkdir "$t"
abi=$t/fixture-public-abi.o
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$p/include" -c "$drv/fixture-public-abi.c" -o "$abi"
for which in cache;do
    python3 - "$p" "$t/build-$which" "$checkout" <<'PY'
from pathlib import Path
import sys,re,shutil
p,t,checkout=map(Path,sys.argv[1:])
t.mkdir()
shutil.copytree(p/'build/src', t/'src')
shutil.copyfile(p/'build/Cargo.lock', t/'Cargo.lock')
src=(p/'build/Cargo.toml').read_text()
src=re.sub(r'path = "(?:[^"]*/)?(src/core|src/syntax|hosts/gpu)"',
           lambda m:'path = "'+str(checkout/m[1])+'"',src)
assert str(checkout/'hosts/gpu') in src
(t/'Cargo.toml').write_text(src)
PY
    (cd "$t/build-$which"; MECH_INLINE_OWNER_RECORDS=12 cargo +nightly-2026-03-03 build --release --locked --offline --no-default-features --lib -j 4)
    cp "$t/build-$which/target/release/libmech_compact_library_host.a" "$t/runtime-$which.a"
done

cd "$checkout"
v=libraries/mechdeflate/vendor/mimalloc
cc -O3 -DNDEBUG -DMI_STATIC_LIB -I "$v/include" -c "$v/src/static.c" -o "$t/allocator.o"
for which in cache;do

  cc -std=c11 -O2 -I"$drv" -I"$p/include" "$s/one-cpu.c" "$abi" "$ref/encoder.o" "$ref/libdeflate-alloc.o" "$ref/libdeflate-arm.o" "$p/build/program.o" "$p/levels/6/program.o" "$t/allocator.o" "$t/runtime-$which.a" -liconv -lresolv -o "$t/one-$which" 2>"$t/one-$which.link" || { tail -15 "$t/one-$which.link";exit 1; }
  cc -std=c11 -O2 -I"$p/include" libraries/mechdeflate/tests/production-consumer.c "$p/build/program.o" "$p/levels/6/program.o" "$t/allocator.o" "$t/runtime-$which.a" -liconv -lresolv -lz -o "$t/consumer-$which" 2>"$t/consumer-$which.link"
  "$t/consumer-$which" > "$t/consumer-$which.out"
  tail -2 "$t/consumer-$which.out"
done
python3 -B "$s/quick-cpu.py" "$release" "$reference" "$t/one-cache" "$t/cache-12.json" 12 fixtures silesia
