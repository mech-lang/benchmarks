#!/usr/bin/env bash
# From the evidence directory. All input paths must be absolute.
set -euo pipefail
s=$(pwd)
compiler=$1
archived=$2
corpus=$3
out=$4
test "$(git -C "$compiler" rev-parse HEAD)" = 14284ebc0c8b9117a708b846436685061f83d6ee
test "$(shasum -a 256 "$archived" | cut -d' ' -f1)" = 065f7a43d21b2bd74fe88d87b7dab79036f511b03c2212c98d27c67b146acee8
shasum -a 256 --quiet -c files.sha256
mkdir "$out"
cp -R emit "$out"
cp check.rs windows.rs restore-oracle.py "$out"
for i in refill rebase selective-producer; do gzip -dc "$i.clif.gz" > "$out/$i.clif"; done
cd "$out"
shasum -a 256 --quiet -c "$s/kernels.sha256"
python3 -B restore-oracle.py "$archived"
python3 -B - "$compiler" <<'PY'
from pathlib import Path
import sys
p=Path('emit/Cargo.toml.in')
p.with_suffix('').write_text(p.read_text().replace('@COMPILER@',sys.argv[1]))
PY
cargo +nightly-2026-03-03 run --offline --locked --manifest-path emit/Cargo.toml -- refill.clif rebase.clif selective-producer.clif kernels.o > emitted.log
cmp emitted.log "$s/emitted.log"
if [[ -z "${CORE_DEPS:-}" ]];then
  cargo +nightly-2026-03-03 build --manifest-path "$compiler/Cargo.toml" --target-dir "$out/core" --locked --release --offline -p mech-core --no-default-features --lib
  CORE_DEPS=$out/core/release/deps
fi
rlibs=("$CORE_DEPS"/libmech_core-*.rlib)
test "${#rlibs[@]}" = 1
rustc +nightly-2026-03-03 --edition 2024 -C opt-level=3 -C strip=debuginfo -L "dependency=$CORE_DEPS" --extern mech_core="${rlibs[0]}" -C "link-arg=$PWD/kernels.o" check.rs -o check
python3 -B - "$s/corpus.json" "$corpus" <<'PY'
from pathlib import Path
from hashlib import sha256
import subprocess,json,sys
manifest,root=map(Path,sys.argv[1:])
files=json.loads(manifest.read_bytes())
assert len(files)==12
for name,d in files.items():
    assert sha256((root/name).read_bytes()).hexdigest()==d['sha256']
with open('all-pages.log','wb') as f:
    subprocess.run(['./check',*[str(root/n) for n in files]],check=True,stdout=f,stderr=subprocess.STDOUT)
PY
cmp all-pages.log "$s/all-pages.log"
cat all-pages.log
