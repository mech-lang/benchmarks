#!/usr/bin/env bash
set -euo pipefail
# Arguments are the clean runtime checkout, pinned compiler, restored winning
# Level 6 source and a fresh package directory. All four paths are absolute.
evidence=$(cd "$(dirname "$0")/.." && pwd)
checkout=$1
cli=$2
level6=$3
out=$4
read -r revision tree < "$evidence/runtime.revision"
test "$(git -C "$checkout" rev-parse HEAD)" = "$revision"
test "$(git -C "$checkout" rev-parse 'HEAD^{tree}')" = "$tree"
test -z "$(git -C "$checkout" status --porcelain)"
read -r compiler_revision compiler_sha < "$evidence/compiler.revision"
test "$(shasum -a 256 "$cli" | cut -d' ' -f1)" = "$compiler_sha"
export RUSTUP_TOOLCHAIN=nightly-2026-03-03
export CARGO_NET_OFFLINE=true
cd "$checkout"
shasum -a 256 --quiet -c "$evidence/runtime-source.sha256"
bash libraries/mechdeflate/build-two-level.sh "$cli" "$out" "$level6"
for obj in build/program.o levels/6/program.o; do
  python3 -B - "$evidence/manifest.json" "$out" "$obj" <<'PY'
import json, sys
from hashlib import sha256
from pathlib import Path
manifest, out, name = sys.argv[1:]
assert sha256((Path(out)/name).read_bytes()).hexdigest() == json.loads(Path(manifest).read_bytes())['files_sha256'][name]
PY
done
