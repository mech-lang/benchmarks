#!/usr/bin/env bash
set -euo pipefail
evidence=$(cd "$(dirname "$0")" && pwd)
compiler_root=$(cd "${1:?clean Mech checkout}" && pwd)
package=$(python3 -c 'from pathlib import Path; import sys; print(Path(sys.argv[1]).resolve())' "${2:?new output directory}")
revision=ba803c40e019ea5288678c3e44e193d784ee5e2e

cd "$compiler_root"
test "$(git rev-parse HEAD)" = "$revision"
test -z "$(git status --porcelain)"
test ! -e "$package"
gzip -dc "$evidence/source.patch.gz" | git apply --check
gzip -dc "$evidence/source.patch.gz" | git apply
export RUSTUP_TOOLCHAIN=nightly-2026-03-03
export CARGO_NET_OFFLINE=true
export CARGO_BUILD_JOBS="${CARGO_BUILD_JOBS:-1}"
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$compiler_root/target}"
CARGO_TARGET_DIR=$(python3 -c 'from pathlib import Path; import sys; print(Path(sys.argv[1]).resolve())' "$CARGO_TARGET_DIR")
cargo rustc --release --locked --offline -p mech \
    --no-default-features --features full_compiler,cranelift_build --bin mech \
    --config 'profile.release.package.mech-math.opt-level=1' \
    --config 'profile.release.package.mech-math.codegen-units=64' \
    --config 'profile.release.package.mech-gpu.opt-level=1' \
    --config 'profile.release.package.mech-gpu.codegen-units=64' -- -C strip=none
bash libraries/mechdeflate/build-two-level.sh "$CARGO_TARGET_DIR/release/mech" "$package"
(
    cd "$package"
    awk '$2 != "lib/libmechdeflate.a"' "$evidence/package-files.sha256" | shasum -a 256 -c -
)
python3 - "$package" <<'PY'
from hashlib import file_digest
import json
from pathlib import Path
import sys
package = Path(sys.argv[1])
manifest = json.loads((package / "manifest.json").read_bytes())
for name, expected in manifest["files_sha256"].items():
    with (package / name).open("rb") as stream:
        assert file_digest(stream, "sha256").hexdigest() == expected, name
PY
