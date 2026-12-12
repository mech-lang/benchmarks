#!/usr/bin/env bash
set -euo pipefail
candidate=$1
pkg='/private/tmp/mechdeflate-quick-20261211/standard-conditional-solver-backedge/standard-package/relocated/mechdeflate'
archive="$pkg/lib/libmechdeflate.a"
support='/private/tmp/mechdeflate-quick-20261211/standard-conditional-solver-backedge/standard-package/public-drivers'
public='/Users/coreymontella/.codex/worktrees/mechdeflate-header-resources/benchmarks/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/checked-per-block-scan/public-drivers'
cc -O2 -Wall -Wextra -Werror -I"$pkg/include" "$public/fixture-public-worker.m" \
    "$support/fixture-public-abi.o" "$candidate/diagnostic.o" "$archive" \
    -framework Foundation -lz -liconv -lresolv \
    "-Wl,-map,$candidate/fixture-link-map.txt" -o "$candidate/fixture-worker" \
    >"$candidate/fixture-link.log" 2>&1
rg -F -q -- "$candidate/diagnostic.o" "$candidate/fixture-link-map.txt"
if rg -F -q -- 'libmechdeflate.a(program.o)' "$candidate/fixture-link-map.txt"; then
    exit 1
fi
python3 -B - "$archive" "$candidate" <<'PY_BINDING'
from hashlib import file_digest
from pathlib import Path
import json
import sys

archive, directory = map(Path, sys.argv[1:])
bindings={'symbol':'mechdeflate_invoke_v1','level':12}
for name, path in (
    ('archive', archive),
    ('fixture_worker', directory/'fixture-worker'),
    ('fixture_link_map', directory/'fixture-link-map.txt'),
    ('replacement_object', directory/'diagnostic.o'),
):
    with path.open('rb') as stream:
        digest = file_digest(stream, 'sha256').hexdigest()
    bindings[name]={'path':str(path),'sha256':digest}
(directory/'fixture-binding.json').write_text(json.dumps(bindings, indent=2)+'\n')
PY_BINDING
