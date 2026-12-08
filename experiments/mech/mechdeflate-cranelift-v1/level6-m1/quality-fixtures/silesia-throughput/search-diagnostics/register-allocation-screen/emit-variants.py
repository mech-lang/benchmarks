"""Compare one compiler setting at a time on the frozen Level 6 program."""

from hashlib import sha256
from pathlib import Path
import re
import subprocess

root = Path("silesia-throughput")
stage = root / "register-allocation-screen"
artifact = root / "window-suffix-monotone/artifact"
compiler = root / "monotone-window-compiler"
qualified = compiler / "guarded-patched"
driver = compiler / "emit-monotone"
profile = (artifact / "compiler.mcfg").read_text()
baseline = [
    f"{name}={value}"
    for name, value in re.findall(r'\{ name: "([A-Z0-9_]+)" value: "([^"]*)" \}', profile)
]
assert len(baseline) == profile.count("{ name:")
preserved_regs = "MECH_COMPACT_PREFER_PRESERVED_REGS=root"
assert preserved_regs in baseline
variants = {
    "register-inputs": [*baseline, "MECH_COMPACT_REGION_REGISTER_INPUTS=1"],
    "default-register-preference": [value for value in baseline if value != preserved_regs],
}
allocation = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o")
baseline_bytes = (qualified / "program.o").read_bytes()

for name, settings in variants.items():
    out = stage / name
    out.mkdir()
    native = out / "native"
    (out / "settings.txt").write_text("\n".join(settings) + "\n")
    with (out / "emit.log").open("w") as log:
        subprocess.run(
            [driver, artifact / "program.mecb", native, *settings],
            stdout=log, stderr=subprocess.STDOUT, check=True,
        )
    obj = native / "program.o"
    obj_bytes = obj.read_bytes()
    print(name, "object", sha256(obj_bytes).hexdigest(), "identical", obj_bytes == baseline_bytes, flush=True)
    if obj_bytes == baseline_bytes:
        continue
    worker = native / "worker"
    subprocess.run(
        ["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
         "fixture-host.o", "fixture-mech.a", obj, allocation, "-o", worker],
        check=True,
    )
    print(name, "worker", sha256(worker.read_bytes()).hexdigest(), flush=True)
