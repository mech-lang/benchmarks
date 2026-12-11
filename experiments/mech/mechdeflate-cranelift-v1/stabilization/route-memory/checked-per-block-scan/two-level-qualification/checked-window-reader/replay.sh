#!/usr/bin/env bash
# From this evidence directory with a fresh absolute output path.
set -euo pipefail
s=$(pwd)
producer=$(cd ../checked-window-producers && pwd)
# The producer replay output supplies compiled callbacks from the same sources.
built=$1
core=$2
corpus=$3
out=$4
shasum -a 256 --quiet -c files.sha256
(cd "$producer" && shasum -a 256 --quiet -c files.sha256)
(cd "$built" && shasum -a 256 --quiet -c "$producer/kernels.sha256")
cmp "$producer/emitted.log" "$built/emitted.log"
cmp "$producer/all-pages.log" "$built/all-pages.log"
mkdir "$out"
cp -R windows serial.rs consume.rs "$out"
cp "$producer/windows.rs" "$out"
cd "$out"
printf '\npub mod read;\n' >> windows.rs
rlibs=("$core"/libmech_core-*.rlib)
test "${#rlibs[@]}" = 1
rustc +nightly-2026-03-03 --edition 2024 -C opt-level=3 -C strip=debuginfo -L "dependency=$core" --extern mech_core="${rlibs[0]}" -C "link-arg=$built/kernels.o" consume.rs -o consume
python3 -B - "$producer/corpus.json" "$corpus" <<'PY'
from pathlib import Path
from hashlib import sha256
import subprocess,json,sys
manifest,root=map(Path,sys.argv[1:])
files=json.loads(manifest.read_bytes())
assert len(files)==12
for name,d in files.items():
    assert sha256((root/name).read_bytes()).hexdigest()==d['sha256']
with open('both-queries.log','wb') as f:
    subprocess.run(['./consume',*[str(root/n) for n in files]],check=True,stdout=f,stderr=subprocess.STDOUT)
PY
cmp both-queries.log "$s/both-queries.log"
cat both-queries.log
