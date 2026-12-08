"""Emit matched compiler-only changes to Level 6 dispatch."""

from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys

root = Path("silesia-throughput")
stage = root / "known-suffix-dispatch"
artifact = root / "window-suffix-monotone/artifact"
qualified = root / "monotone-window-compiler/guarded-patched"
profile = (artifact / "compiler.mcfg").read_text()
baseline = [f"{name}={value}" for name, value in re.findall(r'\{ name: "([A-Z0-9_]+)" value: "([^"]*)" \}', profile)]
assert len(baseline) == profile.count("{ name:")
variants = {
    "control": [],
    "late-loop": ["MECH_COMPACT_LATE_STATE_DISPATCH=loop"],
    "finite": ["MECH_COMPACT_LATE_STATE_DISPATCH=finite"],
    "fold": ["MECH_COMPACT_LITERAL_EDGE_ARGUMENTS=fold"],
    "finite-fold": ["MECH_COMPACT_LATE_STATE_DISPATCH=finite", "MECH_COMPACT_LITERAL_EDGE_ARGUMENTS=fold"],
}
allocator = "/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
for name in sys.argv[1:] or variants:
    change = variants[name]
    out = stage / name
    out.mkdir()
    native = out / "native"
    settings = [*baseline, *change]
    (out / "settings.txt").write_text("\n".join(settings) + "\n")
    with (out / "emit.log").open("w") as log:
        emitted = subprocess.run([stage / "emit-dispatch", artifact / "program.mecb", native, *settings],
                                 stdout=log, stderr=subprocess.STDOUT)
    lines = (out / "emit.log").read_text().splitlines()
    if emitted.returncode != 0:
        print(name, "compiler error", "\n".join(lines[-5:]), flush=True)
        raise SystemExit(emitted.returncode)
    obj = native / "program.o"
    worker = native / "worker"
    subprocess.run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
                    "fixture-host.o", "fixture-mech.a", obj, allocator, "-o", worker], check=True)
    for line in lines:
        if line.startswith(("compact late state dispatch:", "compact root literal edge arguments:")):
            print(name, line, flush=True)
    print(name, "object", sha256(obj.read_bytes()).hexdigest(), "worker", sha256(worker.read_bytes()).hexdigest(), flush=True)
    if name == "control":
        assert obj.read_bytes() == (qualified / "program.o").read_bytes()
        assert worker.read_bytes() == (qualified / "worker").read_bytes()
