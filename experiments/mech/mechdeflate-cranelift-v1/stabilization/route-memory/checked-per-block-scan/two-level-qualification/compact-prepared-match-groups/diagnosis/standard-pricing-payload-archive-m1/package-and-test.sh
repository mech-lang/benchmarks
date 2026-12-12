#!/usr/bin/env bash
set -euo pipefail
root='/private/tmp/mechdeflate-quick-20261211'
trial="/private/tmp/mechdeflate-quick-20261211/standard-empty-payload-rbit"
source='/private/tmp/mechdeflate-quick-20261211/native-bit-extract-trial/source'
output="$trial/standard-package"
references='/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/mech/target/header-resource-results/public-reference-recovery'
drivers='/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/benchmarks/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/checked-per-block-scan/public-drivers'
replay='/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/benchmarks/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/checked-per-block-scan/two-level-qualification/compact-prepared-match-groups/replay'
oracle="$root/evidence/oracles"
comparator="$references/level6/inputs/reference"
export RUSTUP_TOOLCHAIN=nightly-2026-03-03
export CARGO_NET_OFFLINE=true
export CARGO_BUILD_JOBS=1
mkdir "$output"
cd "$source"
shasum -a 256 "$trial/mech" > "$output/compiler.sha256"
date -u > "$output/started"
if ! bash libraries/mechdeflate/build-two-level.sh "$trial/mech" "$output/built" >"$output/build.stdout" 2>"$output/build.stderr"; then
    tail -10 "$output/build.stderr" | cut -c1-340
    exit 1
fi
mkdir "$output/relocated"
mv "$output/built" "$output/relocated/mechdeflate"
pkg="$output/relocated/mechdeflate"
archive="$pkg/lib/libmechdeflate.a"
shasum -a 256 "$archive" > "$output/archive.sha256"
cat "$output/archive.sha256"
shasum -a 256 "$pkg/build/program.o" "$pkg/levels/6/program.o" > "$output/program-objects.sha256"
compare_object() {
    if cmp -s "$1" "$2"; then
        printf 'identical %s %s
' "$1" "$2"
    else
        printf 'different %s %s
' "$1" "$2"
    fi
}
{
    compare_object "$pkg/build/program.o" "/private/tmp/mechdeflate-quick-20261211/level12-empty-payload-flush/bound-reversal/diagnostic.o"
    compare_object "$pkg/levels/6/program.o" "/private/tmp/mechdeflate-quick-20261211/level12-empty-payload-flush/level6-bound/diagnostic.o"
} > "$output/object-comparisons.txt"
cat "$output/object-comparisons.txt"
test "$(rg -c '^identical ' "$output/object-comparisons.txt")" = 2
date -u > "$output/packaged"
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$pkg/include" \
    libraries/mechdeflate/tests/production-consumer.c "$archive" -liconv -lresolv -lz \
    "-Wl,-map,$output/consumer.map" -o "$output/consumer" 2>"$output/consumer-link.stderr"
"$output/consumer" >"$output/consumer.stdout" 2>"$output/consumer.stderr"
cat "$output/consumer.stdout"
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$pkg/include" \
    "$replay/verify-scoped-public.c" "$archive" -liconv -lresolv -pthread \
    -o "$output/concurrent" 2>"$output/concurrent-link.stderr"
mkdir "$output/bounded"
(
    cd "$output/bounded"
    "$output/concurrent" "$references/silesia/x-ray" "$references/silesia/xml"
    python3 -B - "$references" <<'PY'
from hashlib import sha256
import json
from pathlib import Path
import sys
import zlib
reference = Path(sys.argv[1])
expected = json.loads((reference / "level6/verified.json").read_bytes())["silesia"]
for name, file in (("x-ray", "large-one.deflate"), ("xml", "large-two.deflate"), ("xml", "tight-budget.deflate")):
    stream = Path(file).read_bytes()
    observed = {"bytes": len(stream), "sha256": sha256(stream).hexdigest()}
    assert observed == expected[name]["mech"]
    decoder = zlib.decompressobj(-15)
    assert decoder.decompress(stream) + decoder.flush() == (reference / "silesia" / name).read_bytes()
    assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
    print(name, file, len(stream), observed["sha256"])
PY
) >"$output/bounded.stdout" 2>"$output/bounded.stderr"
cat "$output/bounded.stdout"
bash "$drivers/link.sh" "$pkg" "$(cut -d' ' -f1 "$output/archive.sha256")" "$output/public-drivers" \
    >"$output/link.stdout" 2>"$output/link.stderr"
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$drivers" -I"$pkg/include" \
    "$replay/one-cpu.c" "$output/public-drivers/fixture-public-abi.o" \
    "$comparator/encoder.o" "$comparator/libdeflate-alloc.o" "$comparator/libdeflate-arm.o" \
    "$archive" -liconv -lresolv "-Wl,-map,$output/quick.map" -o "$output/one" 2>"$output/quick-link.stderr"
shasum -a 256 -c "$output/archive.sha256"
date -u > "$output/verified"
for level in 6 12; do
    python3 -B "$replay/quick-cpu.py" "$oracle" "$references" "$output/one" "$output/direct-level$level.json" "$level" fixtures silesia
done
shasum -a 256 -c "$output/archive.sha256"
date -u > "$output/finished"
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$pkg/include" \
    -I"$source/libraries/mechdeflate/tests" "/private/tmp/mechdeflate-quick-20261211/single-use-mask-evaluation/stack-boundary.c" \
    "$archive" -liconv -lresolv -lz -o "$output/stack-boundary" >"$output/stack-link.stderr" 2>&1
"$output/stack-boundary" > "$output/stack-boundary.stdout"
cat "$output/stack-boundary.stdout"
test -s "$output/stack-boundary.stdout"
python3 -B "$trial/verify-halfword-package.py" "$trial" '/private/tmp/mechdeflate-quick-20261211/terminal-slide-archive-builder' '/private/tmp/mechdeflate-quick-20261211/medium-pure-scalar-selects' '/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/mech/target/header-resource-results/public-reference-recovery'
bash "$trial/compare-standard.sh"
date -u > "$trial/screens-finished"
