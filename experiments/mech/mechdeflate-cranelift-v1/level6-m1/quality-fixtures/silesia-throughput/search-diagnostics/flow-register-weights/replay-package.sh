#!/bin/zsh
set -eu
root=silesia-throughput
stage="$root/flow-register-weights"
compiler="$root/monotone-window-compiler"
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
out=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1/quality-fixtures/silesia-throughput/search-diagnostics/flow-register-weights
name=$(< "$stage/selected.txt")
unpacked="$stage/replay-inputs"
mkdir "$unpacked"
tar -xzf "$out/sources.tar.gz" -C "$unpacked" "$name"
tar -xzf "$out/profiles.tar.gz" -C "$unpacked" "$name.json"
python3 -B - "$unpacked/$name" "$unpacked/$name.json" "$out/weights-summary.json" "$name" <<'PY'
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

artifact, profile, summary = map(Path, sys.argv[1:4])
mode = sys.argv[4]
profiles = json.loads(summary.read_text())['profiles']
pins = json.loads((artifact/'build-pins.json').read_text())
assert sha256(profile.read_bytes()).hexdigest() == profiles[mode]['profile_sha256']
assert sha256((artifact/'program.mecb').read_bytes()).hexdigest() == pins['canonical']
settings = artifact/'compiler.mcfg'
assert sha256(settings.read_bytes()).hexdigest() == pins['settings']
text, replacements = re.subn(
    r'(MECH_COMPACT_PHASE_REGISTER_WEIGHTS" value: "mech_compact_closed_v2@)[^"]+',
    lambda match: match[1] + str(profile.resolve()), settings.read_text(),
)
assert replacements == 1
settings.write_text(text)
PY
python3 -B "$compiler/emit.py" "$unpacked/$name" "$stage/$name-replay" --driver "$compiler/emit-monotone"
cmp "$stage/$name/native/program.o" "$stage/$name-replay/program.o"
/usr/bin/clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip fixture-host.o fixture-mech.a "$stage/$name-replay/program.o" \
  "$suite/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o" -o "$stage/$name-replay/worker"
cmp "$stage/$name/worker" "$stage/$name-replay/worker"
