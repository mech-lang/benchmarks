#!/bin/zsh
set -eu
root=silesia-throughput
stage="$root/scan-region-layout"
compiler="$root/monotone-window-compiler"
suite=/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip
out=../benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1/quality-fixtures/silesia-throughput/search-diagnostics/scan-region-layout
unpacked="$stage/replay-inputs"
mkdir "$unpacked"
tar -xzf "$out/sources.tar.gz" -C "$unpacked" parser
python3 -B - "$unpacked/parser" <<'PY'
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

artifact = Path(sys.argv[1])
pins = json.loads((artifact/'build-pins.json').read_text())
settings = artifact/'compiler.mcfg'
assert sha256((artifact/'program.mecb').read_bytes()).hexdigest() == pins['canonical']
assert sha256(settings.read_bytes()).hexdigest() == pins['settings']
text, replacements = re.subn(
    r'(MECH_COMPACT_PHASE_CAPTURE_REPORT" value: ")[^"]+',
    lambda match: match[1] + str((artifact/'capture-report').resolve()),
    settings.read_text(),
)
assert replacements == 1
settings.write_text(text)
PY
python3 -B "$compiler/emit.py" "$unpacked/parser" "$stage/parser-replay" --driver "$compiler/emit-monotone"
cmp "$stage/parser/native/program.o" "$stage/parser-replay/program.o"
/usr/bin/clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip fixture-host.o fixture-mech.a "$stage/parser-replay/program.o" \
  "$suite/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o" -o "$stage/parser-replay/worker"
cmp "$stage/parser/worker" "$stage/parser-replay/worker"
