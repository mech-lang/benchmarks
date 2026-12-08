#!/bin/zsh
set -eu
stage=silesia-throughput/parser-spill-attribution
evidence=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1/quality-fixtures/silesia-throughput/search-diagnostics/parser-spill-attribution
unpacked="$stage/repeat-optimizer-package-replay"
mkdir "$unpacked"
tar -xzf "$evidence/replay-inputs.tar.gz" -C "$unpacked"
python3 -B - "$unpacked" <<'PY'
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output
import sys

package = Path(sys.argv[1]).resolve()
lab = Path.cwd()
pins = json.loads((package / "native-input-pins.json").read_text())
commit = check_output(["git", "-C", lab.parent/"compiler", "rev-parse", "HEAD"], text=True).strip()
assert commit == pins["vendor_source_commit"]
for path, hash_ in pins["link_inputs"].items():
    assert sha256(Path(path).read_bytes()).hexdigest() == hash_
frozen = lab/"silesia-throughput/scan-region-layout/parser/native/program.o"
assert sha256(frozen.read_bytes()).hexdigest() == pins["original_object_sha256"]
manifest = package / "replay/Cargo.toml"
text = manifest.read_text()
for name in ("cranelift-codegen", "regalloc2"):
    old = f"../../../../compiler/vendor/{name}"
    assert text.count(old) == 1
    text = text.replace(old, str(lab.parent / f"compiler/vendor/{name}"))
manifest.write_text(text)
PY
CARGO_INCREMENTAL=0 cargo build --offline --release --target-dir "$stage/replay/target" \
  --manifest-path "$unpacked/replay/Cargo.toml" > "$unpacked/build.log" 2>&1
"$stage/replay/target/release/mech-checked-region-replay" "$unpacked/replay/captured-parser.clif" \
  "$unpacked/rebuilt" repeat-optimizer
cmp "$unpacked/rebuilt/region.bin" "$unpacked/replay/exact-flags-control/region.bin"
cmp "$unpacked/rebuilt/region.relocs" "$unpacked/replay/exact-flags-control/region.relocs"
zsh "$unpacked/link-variant.sh" repeat-optimizer-package "$unpacked/rebuilt"
cmp "$stage/repeat-optimizer-package/program.o" "$stage/repeat-optimizer/program.o"
cmp "$stage/repeat-optimizer-package/worker" "$stage/repeat-optimizer/worker"
shasum -a 256 "$stage/repeat-optimizer-package/"{program.o,worker}
