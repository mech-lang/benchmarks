"""Test compiler-proved native regions around the unchanged suffix loops."""

from hashlib import sha256
from pathlib import Path
import json
import re
from subprocess import run

root = Path("silesia-throughput")
stage = root / "descending-suffix"
artifact = root / "window-suffix-monotone/artifact"
compiler = root / "monotone-window-compiler"
qualified = compiler / "guarded-patched"
profile = (artifact / "compiler.mcfg").read_text()
base = [f"{name}={value}" for name, value in re.findall(r'\{ name: "([A-Z0-9_]+)" value: "([^"]*)" \}', profile)]
assert len(base) == profile.count("{ name:")
allocation = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o")
variants = {
    "checked-phase-resume": "25551:25845:25548,27016:27310:27013",
    "checked-phase-prefix": "25516:25845:-,26981:27310:-",
}
for name, region in variants.items():
    out = stage / name
    out.mkdir()
    native = out / "native"
    settings = [*base, f"MECH_COMPACT_CHECKED_PHASE_WINDOWS={region}", "MECH_COMPACT_REGION_REGISTER_INPUTS=1"]
    (out / "settings.txt").write_text("\n".join(settings) + "\n")
    with (out / "emit.log").open("w") as log:
        process = run([compiler / "emit-monotone", artifact / "program.mecb", native, *settings],
                      stdout=log, stderr=log)
    for line in (out / "emit.log").read_text().splitlines():
        if line.startswith(("compact checked region ", "compact checked phase ")):
            print(name, line, flush=True)
    if process.returncode != 0:
        print(name, "emission failed", process.returncode, flush=True)
        continue
    obj = native / "program.o"
    report = json.loads((native / "metadata.json").read_text())
    regions = report.get("checked_phase_regions")
    obj_bytes = obj.read_bytes()
    print(name, "object", sha256(obj_bytes).hexdigest(), "qualified bytes", obj_bytes == (qualified / "program.o").read_bytes(), flush=True)
    if regions is None:
        continue
    (out / "regions.json").write_text(json.dumps(regions, indent=2) + "\n")
    with (out / "link.log").open("w") as log:
        run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
             "fixture-host.o", "fixture-mech.a", obj, allocation, "-o", out / "worker"],
            stdout=log, stderr=log, check=True)
    print(name, "outlined", json.dumps(regions)[:1500], flush=True)
