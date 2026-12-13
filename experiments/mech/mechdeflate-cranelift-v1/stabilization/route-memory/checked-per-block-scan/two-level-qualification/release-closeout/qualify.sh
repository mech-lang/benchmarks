#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd -P)
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 RUSTUP_TOOLCHAIN=nightly-2026-03-03 CARGO_NET_OFFLINE=true CARGO_BUILD_JOBS=1
exec python3 -B "$here/qualify.py" "$@"
