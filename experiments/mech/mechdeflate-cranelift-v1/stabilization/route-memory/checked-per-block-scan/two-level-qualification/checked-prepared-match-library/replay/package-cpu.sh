set -euo pipefail
trial=$1
release=$2
drivers=$3
inputs=$4
ref=$5
base=$(dirname "$trial")
export RUSTUP_TOOLCHAIN=nightly-2026-03-03
export CARGO_NET_OFFLINE=true
mkdir "$trial/package-run"
root="$trial/package-run"
date -u > "$root/started"
git rev-parse HEAD > "$root/base.txt"
git diff --check
git diff HEAD -- hosts/gpu/src/native_artifact > "$root/tracked.patch"
shasum -a 256 "$trial/mech" > "$root/compiler.sha256"
bash libraries/mechdeflate/build-two-level.sh "$trial/mech" "$root/built" "$release/production-builds/mechdeflate_level6.mec" >"$root/build.stdout" 2>"$root/build.stderr" || { tail -8 "$root/build.stderr" |cut -c1-240; exit 1; }
date -u > "$root/packaged"
mkdir "$root/relocated"
mv "$root/built" "$root/relocated/mechdeflate"
pkg="$root/relocated/mechdeflate"
lib="$pkg/lib/libmechdeflate.a"
shasum -a 256 "$lib" > "$root/archive.sha256"
cat "$root/archive.sha256"
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$pkg/include" libraries/mechdeflate/tests/production-consumer.c "$lib" -liconv -lresolv -lz "-Wl,-map,$root/consumer.map" -o "$root/consumer" 2>"$root/consumer-link.stderr"
"$root/consumer" >"$root/consumer.stdout" 2>"$root/consumer.stderr"
cat "$root/consumer.stdout" | tail -4 | cut -c1-180
bash "$drivers/link.sh" "$pkg" "$(cut -d' ' -f1 "$root/archive.sha256")" "$root/public-drivers" >"$root/link.stdout" 2>"$root/link.stderr"
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$drivers" -I"$pkg/include" "$base/one-cpu.c" "$root/public-drivers/fixture-public-abi.o" "$inputs/encoder.o" "$inputs/libdeflate-alloc.o" "$inputs/libdeflate-arm.o" "$lib" -liconv -lresolv "-Wl,-map,$root/quick.map" -o "$root/one" 2>"$root/quick-link.stderr"
shasum -a 256 -c "$root/archive.sha256"
date -u > "$root/verified"
for level in 6 12; do
  python3 -B "$base/quick-cpu.py" "$release" "$ref" "$root/one" "$root/quick$level.json" "$level" fixtures silesia
done
date -u > "$root/finished"
