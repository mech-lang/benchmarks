#!/usr/bin/env bash
# Run from the evidence directory. Keep the two diagnostic builds separate.
set -euo pipefail
s=$(pwd)
p=$1     # Absolute path of the unpacked checked-window-products package
release=$2  # Standard release oracle with level6-full/verified.json
reference=$3 # Restored public reference tree with local fixture paths
before=$4   # Compiler checkout at the original revision
page=$5     # Compiler checkout at the new revision
t=$6        # New absolute output directory
drv=$(cd ../../public-drivers && pwd)
ref=$reference/level6/inputs/reference
test "$(git -C "$before" rev-parse HEAD)" = a710787a186a6d3240d264bb1f13ee4378bb7dca
test "$(git -C "$page" rev-parse HEAD)" = 0bbfe61731f6b2224b3c549d5c2881c8c954204b
test "$(shasum -a 256 "$p/lib/libmechdeflate.a" |cut -d" " -f1)" = f0a4c2102744c23d1ecc4e31d13c9d49eaf1091d6da991556a7ee0c8a89ebc75
mkdir "$t"
abi=$t/fixture-public-abi.o
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$p/include" -c "$drv/fixture-public-abi.c" -o "$abi"
for which in before page;do
    checkout=$before
    if test "$which" = page;then checkout=$page;fi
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
python3 - "$reference" "$s/trace-names.txt" > "$t/allocation.inputs" <<'PY'
from pathlib import Path
import json,sys
fixtures=json.loads((Path(sys.argv[1])/'level12-fixture-stage/fixtures.json').read_text())
by_name={v['name']:v for v in fixtures}
for name in Path(sys.argv[2]).read_text().splitlines():
    f=by_name[name]
    print(f['input'],f['prefix'],f['capacity'],name)
PY
cd "$page"
v=libraries/mechdeflate/vendor/mimalloc
cc -O3 -DNDEBUG -DMI_STATIC_LIB -Dmi_zalloc_aligned=measured_zalloc_aligned -I "$v/include" -c "$v/src/static.c" -o "$t/allocation-measured.o"
cc -O3 -DNDEBUG -DMI_STATIC_LIB -I "$v/include" -c "$v/src/static.c" -o "$t/allocator.o"
for which in before page;do
  cc -std=c11 -O2 -I"$drv" -I"$p/include" "$s/allocation-probe.c" "$abi" "$p/build/program.o" "$p/levels/6/program.o" "$t/allocation-measured.o" "$t/runtime-$which.a" -liconv -lresolv -o "$t/trace-$which" 2>"$t/trace-$which.link" || { tail -15 "$t/trace-$which.link";exit 1; }
  cc -std=c11 -O2 -I"$drv" -I"$p/include" "$s/one-cpu.c" "$abi" "$ref/encoder.o" "$ref/libdeflate-alloc.o" "$ref/libdeflate-arm.o" "$p/build/program.o" "$p/levels/6/program.o" "$t/allocator.o" "$t/runtime-$which.a" -liconv -lresolv -o "$t/one-$which" 2>"$t/one-$which.link" || { tail -15 "$t/one-$which.link";exit 1; }
  cc -std=c11 -O2 -I"$p/include" libraries/mechdeflate/tests/production-consumer.c "$p/build/program.o" "$p/levels/6/program.o" "$t/allocator.o" "$t/runtime-$which.a" -liconv -lresolv -lz -o "$t/consumer-$which" 2>"$t/consumer-$which.link"
  "$t/consumer-$which" > "$t/consumer-$which.out"
  tail -2 "$t/consumer-$which.out"
done
for level in 12 6;do
    for which in before page;do
        "$t/trace-$which" "$level" <"$t/allocation.inputs" >"$t/trace-$which-$level.txt"
        python3 -B "$s/primed-cpu.py" "$release" "$reference" "$t/one-$which" "$t/$which-$level-primed.json" "$level" fixtures
    done
done
