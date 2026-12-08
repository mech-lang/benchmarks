"""Replay the measured inline worker using a standalone compiler profile."""

import json
from pathlib import Path
import re
from shutil import copy2
from subprocess import run

root = Path("silesia-throughput")
stage = root / "phase-loop-cleanup"
selected = stage / "local-cleanup-inline"
base = root / "window-suffix-monotone/artifact"
compiler = root / "monotone-window-compiler"
profile = (base / "compiler.mcfg").read_text()
base_settings = dict(re.findall(r'\{ name: "([A-Z0-9_]+)" value: "([^"]*)" \}', profile))
settings = dict(line.split("=", 1) for line in (selected / "settings.txt").read_text().splitlines()
                if not line.startswith("MECH_COMPACT_PHASE_CAPTURE_REPORT="))
assert all(settings[name] == value for name, value in base_settings.items())
new = [(name, value) for name, value in settings.items() if name not in base_settings]
assert new and profile.count("  ]\n}") == 1
insert = "".join(f"    {{ name: {json.dumps(name)} value: {json.dumps(value)} }}\n" for name, value in new)
output = selected / "replay"
output.mkdir()
copy2(base / "program.mecb", output / "program.mecb")
(output / "compiler.mcfg").write_text(profile.replace("  ]\n}", insert + "  ]\n}"))
native = output / "artifact"
with (output / "emit.log").open("w") as log:
    run(["python3", "-B", compiler / "emit.py", output, native, "--driver", stage / "emit-phase-loop"],
        stdout=log, stderr=log, check=True)
object_file = native / "program.o"
assert object_file.read_bytes() == (selected / "native/program.o").read_bytes()
allocation = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o")
with (output / "link.log").open("w") as log:
    run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
         "fixture-host.o", "fixture-mech.a", object_file, allocation, "-o", output / "worker"],
        stdout=log, stderr=log, check=True)
assert (output / "worker").read_bytes() == (selected / "worker").read_bytes()
print("Replay reproduced the native object and linked worker byte for byte.")
