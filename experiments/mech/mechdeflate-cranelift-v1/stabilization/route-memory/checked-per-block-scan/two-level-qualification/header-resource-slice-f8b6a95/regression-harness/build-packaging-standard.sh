#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
python3 -B "$here/run-regressions.py" "$@" --suite packaging
