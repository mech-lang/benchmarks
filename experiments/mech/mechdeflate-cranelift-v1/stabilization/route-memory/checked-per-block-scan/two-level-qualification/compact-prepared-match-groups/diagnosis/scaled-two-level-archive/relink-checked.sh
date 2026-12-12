#!/usr/bin/env bash
set -euo pipefail
trial='/private/tmp/mechdeflate-quick-20261211/scaled-archive-screen'
out="$trial/checked-relink"
prior='/private/tmp/mechdeflate-quick-20261211/short-input-bounds/release/standard-package'
base="$prior/relocated/mechdeflate"
level6='/private/tmp/mechdeflate-quick-20261211/short-input-bounds/checked-resources/level6-scaled-and-owners/diagnostic.o'
level12='/private/tmp/mechdeflate-quick-20261211/short-seek-pairs/level12-scaled/diagnostic.o'
ref='/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/mech/target/header-resource-results/public-reference-recovery'
drivers='/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/benchmarks/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/checked-per-block-scan/public-drivers'
replay='/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/benchmarks/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/checked-per-block-scan/two-level-qualification/compact-prepared-match-groups/replay'
comparator="$ref/level6/inputs/reference"
pkg="$out/relocated/mechdeflate"
mkdir -p "$pkg"/{lib,include,build,levels/6,licenses}
shasum -a 256 -c "$trial/expected-objects.sha256"
shasum -a 256 -c "$prior/archive.sha256"

old_archive="$base/lib/libmechdeflate.a"
candidate="$pkg/lib/libmechdeflate.a"
cp "$base/include/mechdeflate.h" "$pkg/include/mechdeflate.h"
cp "$base/CONSUMER.md" "$pkg/CONSUMER.md"
cp "$base/licenses/"* "$pkg/licenses/"
cp "$trial/source/libraries/mechdeflate/compiler.mcfg" "$pkg/compiler.mcfg"
cp "$trial/source/libraries/mechdeflate/level6.mcfg" "$pkg/levels/6/compiler.mcfg"
cp "$level12" "$pkg/build/program.o"
cp "$level6" "$pkg/levels/6/program.o"
mkdir "$out/link-inputs"
cp "$old_archive" "$out/link-inputs/runtime-and-allocator.a"
cp "$level12" "$out/link-inputs/program.o"
cp "$level6" "$out/link-inputs/level6.o"
ar -d "$out/link-inputs/runtime-and-allocator.a" program.o level6.o
libtool -static -o "$candidate" "$out/link-inputs/runtime-and-allocator.a" \
  "$out/link-inputs/program.o" "$out/link-inputs/level6.o" > "$out/archive-link.log" 2>&1
python3 -B - "$old_archive" "$candidate" "$level12" "$level6" "$out/member-checks.json" <<'PY'
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

old, new, object12, object6, checks = map(Path, sys.argv[1:])
replaced = {"program.o": object12, "level6.o": object6}

def census(path):
    members, programs = Counter(), {}
    with path.open("rb") as stream:
        assert stream.read(8) == b"!<arch>\n"
        while raw := stream.read(60):
            assert len(raw) == 60 and raw[58:] == b"`\n"
            token, size = raw[:16].rstrip(), int(raw[48:58])
            entry = stream.read(size)
            assert len(entry) == size
            if size % 2:
                assert stream.read(1) == b"\n"
            if token.startswith(b"#1/"):
                width = int(token[3:])
                token, entry = entry[:width].rstrip(b"\0"), entry[width:]
            name = token.decode("ascii").rstrip("/")
            if name.startswith("__.SYMDEF") or not name:
                continue
            if name in replaced:
                assert name not in programs
                programs[name] = entry
            else:
                members[name, sha256(entry).hexdigest()] += 1
    assert set(programs) == set(replaced)
    return members, programs

before, original_programs = census(old)
after, current_programs = census(new)
assert before == after
for name, actual in current_programs.items():
    expected = replaced[name].read_bytes()
    # BSD ar includes trailing zeroes to align Mach-O members.
    assert actual.startswith(expected) and len(actual) - len(expected) < 8
    assert not any(actual[len(expected):])
checks.write_text(json.dumps({
    "unchanged_runtime_and_allocator_members": sum(after.values()),
    "baseline_archive_sha256": sha256(old.read_bytes()).hexdigest(),
    "relinked_archive_sha256": sha256(new.read_bytes()).hexdigest(),
    "objects": {name: sha256(source.read_bytes()).hexdigest() for name, source in replaced.items()},
}, indent=2) + "\n")
PY
shasum -a 256 "$candidate" > "$out/archive.sha256"
shasum -a 256 "$pkg/build/program.o" "$pkg/levels/6/program.o" > "$out/program-objects.sha256"
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$pkg/include" \
    "$trial/source/libraries/mechdeflate/tests/production-consumer.c" "$candidate" -liconv -lresolv -lz \
    -o "$out/consumer" > "$out/consumer-link.log" 2>&1
"$out/consumer" > "$out/consumer.stdout"
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$pkg/include" \
    "$replay/verify-scoped-public.c" "$candidate" -liconv -lresolv -pthread \
    -o "$out/concurrent" > "$out/concurrent-link.log" 2>&1
mkdir "$out/bounded"
(
    cd "$out/bounded"
    "$out/concurrent" "$ref/silesia/x-ray" "$ref/silesia/xml"
    python3 -B - "$ref" <<'PY'
from hashlib import sha256
from pathlib import Path
import json,sys,zlib
path=Path(sys.argv[1])
oracle=json.loads((path/"level6/verified.json").read_text())["silesia"]
for name,file in (("x-ray","large-one.deflate"),("xml","large-two.deflate"),("xml","tight-budget.deflate")):
    body=Path(file).read_bytes()
    decoded=zlib.decompressobj(-15)
    assert decoded.decompress(body)+decoded.flush()==(path/"silesia"/name).read_bytes()
    assert decoded.eof and not decoded.unused_data and not decoded.unconsumed_tail
    assert {"bytes":len(body),"sha256":sha256(body).hexdigest()}==oracle[name]["mech"]
    print(name,file,len(body),sha256(body).hexdigest())
PY
) > "$out/bounded.stdout" 2>&1
bash "$drivers/link.sh" "$pkg" "$(cut -d ' ' -f 1 "$out/archive.sha256")" "$out/public-drivers" \
    > "$out/driver-link.log" 2>&1
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$drivers" -I"$pkg/include" \
    "$replay/one-cpu.c" "$out/public-drivers/fixture-public-abi.o" \
    "$comparator/encoder.o" "$comparator/libdeflate-alloc.o" "$comparator/libdeflate-arm.o" \
    "$candidate" -liconv -lresolv -o "$out/one" > "$out/quick-link.log" 2>&1
cc -std=c11 -O2 -Wall -Wextra -Werror -I"$pkg/include" -I"$trial/source/libraries/mechdeflate/tests" \
    '/private/tmp/mechdeflate-quick-20261211/single-use-mask-evaluation/stack-boundary.c' "$candidate" -liconv -lresolv -lz \
    -o "$out/stack-boundary" > "$out/stack-link.log" 2>&1
"$out/stack-boundary" > "$out/stack-boundary.stdout"
shasum -a 256 -c "$out/archive.sha256"
date -u > "$out/verified"
cat "$out/member-checks.json" "$out/consumer.stdout" "$out/stack-boundary.stdout"
