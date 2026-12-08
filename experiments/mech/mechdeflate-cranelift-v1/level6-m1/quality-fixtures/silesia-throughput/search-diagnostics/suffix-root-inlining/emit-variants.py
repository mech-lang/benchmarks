"""Emit matched suffix loops with the unobserved compact entry inliner."""

from hashlib import sha256
from pathlib import Path
import re
import subprocess

root = Path("silesia-throughput")
stage = root / "suffix-root-inlining"
work = root / "suffix-helper"
qualified = root / "monotone-window-compiler/guarded-patched"
profile = root / "window-suffix-monotone/artifact/compiler.mcfg"
profile_text = profile.read_text()
settings = [f"{key}={value}" for key, value in re.findall(r'\{ name: "([A-Z0-9_]+)" value: "([^"]*)" \}', profile_text)]
assert len(settings) == profile_text.count("{ name:")
common = [
    "MECH_COMPACT_READONLY_SCALAR_RESULTS=1",
    "MECH_COMPACT_INLINE_UNOBSERVED_ROOT=1",
    "MECH_COMPACT_INLINE_SINGLE_CALLS=preselected",
]
alloc = "/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
trial = {
    "fused": (work / "fused-scalar/program.mecb", (26013, 27472)),
    "flat": (work / "flat-scalar/program.mecb", (26013, 27475)),
    "tagged": (profile.parent / "program.mecb", (26013, 27472)),
}
for name, (plan, headers) in trial.items():
    variant = stage / name
    variant.mkdir()
    output = variant / "native"
    selected = ",".join(f"mech_compact_numeric_{header}{suffix}" for header in headers for suffix in ("", "_vector"))
    arguments = [*settings, *common, f"MECH_COMPACT_INLINE_SYMBOLS={selected}"]
    (variant / "settings.txt").write_text("\n".join(arguments) + "\n")
    with (variant / "emit.log").open("w") as log:
        subprocess.run([stage / "emit-inline", plan, output, *arguments], stdout=log, stderr=subprocess.STDOUT, check=True)
    obj = output / "program.o"
    linked = output / "worker"
    subprocess.run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
                    "fixture-host.o", "fixture-mech.a", obj, alloc, "-o", linked], check=True)
    logs = (variant / "emit.log").read_text()
    projection = re.findall(r"compact native preselected inline: .*", logs)
    print(name, projection, sha256(obj.read_bytes()).hexdigest(), sha256(linked.read_bytes()).hexdigest(), flush=True)
    if name == "tagged":
        assert obj.read_bytes() == (qualified / "program.o").read_bytes()
        assert linked.read_bytes() == (qualified / "worker").read_bytes()
