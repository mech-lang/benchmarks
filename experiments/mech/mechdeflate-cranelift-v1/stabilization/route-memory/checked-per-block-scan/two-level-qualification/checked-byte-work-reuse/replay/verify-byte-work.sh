
set -euo pipefail
s=$1
t=$2
release=$3
reference=$4
drv=$5
p=$s/complete-writers/package-run/relocated/mechdeflate
export RUSTUP_TOOLCHAIN=nightly-2026-03-03
export CARGO_NET_OFFLINE=true
mkdir "$t"
date -u > "$t/started"
git rev-parse HEAD > "$t/base.txt"
git diff --check
git diff > "$t/changes.patch"
shasum -a 256 "$s/verified-epochs/mech" > "$t/compiler.sha256"
bash libraries/mechdeflate/build-two-level.sh "$s/verified-epochs/mech" "$t/package" "$release/production-builds/mechdeflate_level6.mec" > "$t/package.stdout" 2> "$t/package.stderr" || { tail -12 "$t/package.stderr"; exit 1; }
q=$t/package
lib=$q/lib/libmechdeflate.a
shasum -a 256 "$lib" > "$t/archive.sha256"
for obj in build/program.o levels/6/program.o; do
  cmp "$p/$obj" "$q/$obj"
done
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$q/include" libraries/mechdeflate/tests/production-consumer.c "$lib" -liconv -lresolv -lz "-Wl,-map,$t/consumer.map" -o "$t/consumer" 2>"$t/consumer-link.stderr"
"$t/consumer" > "$t/consumer.stdout"
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$q/include" -c "$drv/fixture-public-abi.c" -o "$t/fixture-public-abi.o"
ref=$reference/level6/inputs/reference
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$drv" -I"$q/include" "$s/one-cpu.c" "$t/fixture-public-abi.o" "$ref/encoder.o" "$ref/libdeflate-alloc.o" "$ref/libdeflate-arm.o" "$lib" -liconv -lresolv "-Wl,-map,$t/driver.map" -o "$t/one" 2>"$t/driver-link.stderr"
shasum -a 256 -c "$t/archive.sha256"
for level in 6 12; do
  if [ "$level" = 6 ]; then
    python3 -B "$s/primed-cpu.py" "$release" "$reference" "$s/complete-writers/package-run/one" "$t/prior-$level-fixtures.json" "$level" fixtures
    python3 -B "$s/primed-cpu.py" "$release" "$reference" "$t/one" "$t/reused-$level-fixtures.json" "$level" fixtures
  else
    python3 -B "$s/primed-cpu.py" "$release" "$reference" "$t/one" "$t/reused-$level-fixtures.json" "$level" fixtures
    python3 -B "$s/primed-cpu.py" "$release" "$reference" "$s/complete-writers/package-run/one" "$t/prior-$level-fixtures.json" "$level" fixtures
  fi
done
date -u > "$t/finished"
