"""Compare native leaf allocation and local control-flow cleanup."""

from hashlib import sha256
from pathlib import Path
import json
from subprocess import run
import sys

root = Path("silesia-throughput")
stage = root / "phase-loop-cleanup"
artifact = root / "window-suffix-monotone/artifact"
control = root / "deferred-phase-cleanup/caller-cleanup"
original = [line for line in (control / "settings.txt").read_text().splitlines()
            if not line.startswith("MECH_COMPACT_PHASE_CAPTURE_REPORT=")]
cleanup = ["MECH_COMPACT_PHASE_LOCAL_CLEANUP=1", "MECH_COMPACT_PHASE_THREAD_STATE_DISPATCH=1"]
variants = {
    "control": [],
    "leaf-registers": ["MECH_COMPACT_PHASE_LEAF_CALLER_REGISTERS=1"],
    "local-cleanup": cleanup,
    "local-cleanup-leaf": [*cleanup, "MECH_COMPACT_PHASE_LEAF_CALLER_REGISTERS=1"],
    "local-cleanup-inline": [*cleanup, "MECH_COMPACT_PHASE_INLINE_OPTIMIZED_BODY=1"],
}
allocation = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o")

for name in sys.argv[1:] or variants:
    changes = variants[name]
    out = stage / name
    out.mkdir()
    native = out / "native"
    settings = [*original, *changes, f"MECH_COMPACT_PHASE_CAPTURE_REPORT={out / 'capture-report'}"]
    (out / "settings.txt").write_text("\n".join(settings) + "\n")
    with (out / "emit.log").open("w") as log:
        result = run([stage / "emit-phase-loop", artifact / "program.mecb", native, *settings],
                     stdout=log, stderr=log)
    if result.returncode:
        print(name, "compiler error", result.returncode, flush=True)
        continue
    for line in (out / "emit.log").read_text().splitlines():
        if "local dispatch:" in line or "local CFG:" in line:
            print(name, line, flush=True)
    obj = native / "program.o"
    contents = obj.read_bytes()
    identical = contents == (control / "native/program.o").read_bytes()
    print(name, "object", sha256(contents).hexdigest(), "identical", identical, flush=True)
    if name == "control":
        assert identical
        continue
    if identical:
        continue
    metadata = json.loads((native / "metadata.json").read_text())
    reports = metadata["checked_phase_regions"]
    assert len(reports) == 2 and all(phase["register_input_words"] == 8 for phase in reports)
    if name.endswith("-inline"):
        assert all(phase["caller_inlined"] for phase in reports)
    (out / "regions.json").write_text(json.dumps(reports, indent=2) + "\n")
    with (out / "link.log").open("w") as log:
        run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
             "fixture-host.o", "fixture-mech.a", obj, allocation, "-o", out / "worker"],
            stdout=log, stderr=log, check=True)
    print(name, [(report["code_bytes"], report["stack_bytes"]) for report in reports], flush=True)
