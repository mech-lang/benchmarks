#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
deps=$1
prior=$2
out=$3
manifest=$4
corpus=$5
python3 -B - "$here/identities.json" "$prior" <<'PY'
from hashlib import sha256
from pathlib import Path
import json,sys
pins, prior = map(Path,sys.argv[1:])
p = json.loads(pins.read_bytes())
for name, key in {
    'kernels.o':'compiled_worker_object_sha256',
    'windows.rs':'windows_source_sha256',
    'serial.rs':'reference_history_sha256',
}.items():
    assert sha256((prior/name).read_bytes()).hexdigest() == p[key]
PY
mkdir "$out"
cd "$out"
cp "$prior"/{windows.rs,compiled.rs,serial.rs,kernels.o} .
cp -R "$prior/windows" windows
cp "$here/fill-worker-hook.rs" windows/fill_worker_hook.rs
echo 'pub(super) mod fill_worker_hook;' >> windows.rs
cp "$here/check-fill-worker-hook.rs" check.rs
rlibs=("$deps"/libmech_core-*.rlib)
test "${#rlibs[@]}" = 1
rustc +nightly-2026-03-03 --edition 2024 -C opt-level=3 -C strip=debuginfo -L "dependency=$deps" --extern mech_core="${rlibs[0]}" -C "link-arg=$PWD/kernels.o" check.rs -o verify 2>build.log
python3 -B - "$manifest" "$corpus" <<'PY'
from hashlib import sha256
import json, sys, subprocess
from pathlib import Path
manifest, corpus = map(Path, sys.argv[1:])
files = json.loads(manifest.read_bytes())
assert len(files) == 12
for key, entry in files.items():
    assert sha256((corpus / key).read_bytes()).hexdigest() == entry['sha256']
subprocess.run(['./verify', *map(str, (corpus / key for key in files))], check=True)
PY
