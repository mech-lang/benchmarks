"""Emit a matched register-weight control and a weighted input-limit worker."""

from hashlib import sha256
from pathlib import Path
import subprocess
import sys

root = Path("silesia-throughput")
stage = root / "suffix-register-weights"
qualified = root / "monotone-window-compiler/guarded-patched"
artifact = root / "window-suffix-monotone/artifact"
passive = root / "passive-source-locations"
baseline = [line for line in (stage / "capture-settings.txt").read_text().splitlines()
            if not line.startswith("MECH_COMPACT_ROUTE_DUMP=")]
allocation = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o")
qualified_bytes = (qualified / "program.o").read_bytes()
for name in sys.argv[1:] or ("control", "input-limit"):
    case = stage / f"{name}-build"
    case.mkdir()
    settings = [*baseline, f"MECH_COMPACT_PHASE_REGISTER_WEIGHTS=mech_compact_closed_v2@{stage / (name + '.json')}"]
    (case / "settings.txt").write_text("\n".join(settings) + "\n")
    native = case / "native"
    with (case / "emit.log").open("w") as log:
        subprocess.run(
            [passive / "emit-passive", artifact / "program.mecb", native, *settings],
            stdout=log, stderr=subprocess.STDOUT, check=True,
        )
    obj = native / "program.o"
    native_bytes = obj.read_bytes()
    identical = native_bytes == qualified_bytes
    print(name, "object", sha256(native_bytes).hexdigest(), "identical", identical, flush=True)
    if name == "control":
        assert identical, "explicit loop weights changed the matched control"
    elif not identical:
        worker = native / "worker"
        subprocess.run(
            ["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
             "fixture-host.o", "fixture-mech.a", obj, allocation, "-o", worker],
            check=True,
        )
        print(name, "worker", sha256(worker.read_bytes()).hexdigest(), flush=True)
