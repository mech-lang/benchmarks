"""Compare checked-phase calling conventions on the frozen Level 6 program."""

from hashlib import sha256
from pathlib import Path
import json
from subprocess import run
import sys

root = Path("silesia-throughput")
stage = root / "direct-phase-abi"
prior = root / "descending-suffix/checked-phase-resume"
qualified = root / "monotone-window-compiler/guarded-patched"
artifact = root / "window-suffix-monotone/artifact"
baseline = (prior / "settings.txt").read_text().splitlines()
assert "MECH_COMPACT_REGION_REGISTER_INPUTS=1" in baseline
assert "MECH_COMPACT_REGION_REGISTER_OUTPUTS=1" in baseline
direct = "MECH_COMPACT_PHASE_DIRECT_CAPTURE_ABI=1"
resume = "MECH_COMPACT_PHASE_RESUME_REGISTER_OUTPUTS=1"

variants = {
    "qualified-control": (qualified / "program.o", []),
    "packet-control": (prior / "native/program.o", []),
    "direct-captures": (None, [direct]),
    "register-resume": (None, [resume]),
    "direct-and-register-resume": (None, [direct, resume]),
    "cleanup-in-caller": (None, [direct]),
}
allocator = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o")
for name in sys.argv[1:] or variants:
    expected, changes = variants[name]
    out = stage / name
    out.mkdir()
    native = out / "native"
    settings = baseline.copy()
    if name == "qualified-control":
        settings = [value for value in settings
                    if not value.startswith(("MECH_COMPACT_CHECKED_PHASE_WINDOWS=", "MECH_COMPACT_REGION_REGISTER_INPUTS="))]
    else:
        settings.append(f"MECH_COMPACT_PHASE_CAPTURE_REPORT={out / 'capture-report'}")
    if name == "cleanup-in-caller":
        settings = [value for value in settings if not value.startswith("MECH_COMPACT_CHECKED_PHASE_WINDOWS=")]
        settings.append("MECH_COMPACT_CHECKED_PHASE_WINDOWS=25516:25845:200607,26981:27310:209546")
    settings.extend(changes)
    (out / "settings.txt").write_text("\n".join(settings) + "\n")
    with (out / "emit.log").open("w") as log:
        run([stage / "emit-direct-phase", artifact / "program.mecb", native, *settings],
            stdout=log, stderr=log, check=True)
    obj = native / "program.o"
    payload = obj.read_bytes()
    print(name, "object", sha256(payload).hexdigest(), flush=True)
    report = json.loads((native / "metadata.json").read_text()).get("checked_phase_regions")
    if expected is not None:
        assert payload == expected.read_bytes()
        if name == "qualified-control":
            assert report is None
        continue
    assert payload != (prior / "native/program.o").read_bytes()
    if name == "cleanup-in-caller":
        print(name, report, flush=True)
        if report is None:
            continue
    assert len(report) == 2, report
    if direct in changes and name != "cleanup-in-caller":
        assert all(phase["direct_input_words"] == 16 for phase in report), report
    if resume in changes:
        assert all(phase["register_output_words"] == 1 for phase in report), report
    (out / "regions.json").write_text(json.dumps(report, indent=2) + "\n")
    with (out / "link.log").open("w") as log:
        run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
             "fixture-host.o", "fixture-mech.a", obj, allocator, "-o", out / "worker"],
            stdout=log, stderr=log, check=True)
    print(name, report, flush=True)
