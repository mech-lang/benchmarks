"""Emit the same search with and without a caller-owned cleanup continuation."""

from hashlib import sha256
import json
from pathlib import Path
from subprocess import run

root = Path("silesia-throughput")
stage = root / "deferred-phase-cleanup"
artifact = root / "window-suffix-monotone/artifact"
control = root / "direct-phase-abi/direct-and-register-resume"
settings = [line for line in (control / "settings.txt").read_text().splitlines()
            if not line.startswith("MECH_COMPACT_PHASE_CAPTURE_REPORT=")]
allocation = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o")

for name, cleanup in (("direct-abi-control", False), ("caller-cleanup", True)):
    out = stage / name
    out.mkdir()
    native = out / "native"
    flags = [*settings, f"MECH_COMPACT_PHASE_CAPTURE_REPORT={out / 'capture-report'}"]
    if cleanup:
        flags.append("MECH_COMPACT_PHASE_DEFER_CLEANUP=25551:200607,27016:209546")
    (out / "settings.txt").write_text("\n".join(flags) + "\n")
    with (out / "emit.log").open("w") as log:
        run([stage / "emit-deferred", artifact / "program.mecb", native, *flags],
            stdout=log, stderr=log, check=True)
    obj = native / "program.o"
    obj_bytes = obj.read_bytes()
    regions = json.loads((native / "metadata.json").read_text()).get("checked_phase_regions")
    print(name, "object", sha256(obj_bytes).hexdigest(), "regions", regions, flush=True)
    if not cleanup:
        assert obj_bytes == (control / "native/program.o").read_bytes()
        continue
    if regions is None:
        continue
    assert len(regions) == 2 and all(report["caller_cleanup"] for report in regions)
    (out / "regions.json").write_text(json.dumps(regions, indent=2) + "\n")
    with (out / "link.log").open("w") as log:
        run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
             "fixture-host.o", "fixture-mech.a", obj, allocation, "-o", out / "worker"],
            stdout=log, stderr=log, check=True)
