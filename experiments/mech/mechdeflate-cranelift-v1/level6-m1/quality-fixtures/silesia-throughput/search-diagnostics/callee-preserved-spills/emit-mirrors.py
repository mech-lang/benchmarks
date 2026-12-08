"""Emit a control or call-aware register-cache worker from the same program."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from subprocess import STDOUT, run


cli = ArgumentParser(description=__doc__)
cli.add_argument("mode", choices=("compiler-control", "profiled-control", "mirrors", "profiled-mirrors"))
cli.add_argument("--replay", action="store_true")
args = cli.parse_args()
if args.replay and args.mode != "profiled-mirrors":
    cli.error("--replay requires profiled-mirrors")
stage = Path(__file__).resolve().parent
root = stage.parent
lab = root.parent
baseline = json.loads((root / "latest-qualified.json").read_text())
artifact = Path(baseline["artifact"])
control = Path(baseline["worker"])
label = "profiled-replay" if args.replay else args.mode
native = stage / label
settings = [f"{name}={value}" for name, value in re.findall(
    r'\{ name: "([A-Z0-9_]+)" value: "([^"]*)" \}', (artifact / "compiler.mcfg").read_text())]
if args.mode in ("mirrors", "profiled-mirrors"):
    settings = [setting for setting in settings if not setting.startswith("MECH_COMPACT_PAIR_REGISTER_SPILLS=")]
    settings.extend((
        "MECH_COMPACT_PAIR_REGISTER_SPILLS=" + ("1" if args.replay else "checked"),
        "MECH_COMPACT_FP_SPILL_SLOTS=mech_compact_closed_v2@" + ("1" if args.mode == "profiled-mirrors" else "8"),
        f"MECH_INSPECT_FP_SPILL_CACHE={stage / (args.mode + '-plans')}",
    ))
if args.mode == "profiled-mirrors":
    stack = json.loads((stage / "ranked-stack-reloads.json").read_text())["stack_load_seconds"]
    offsets = sorted(stack, key=stack.get, reverse=True)[:6]
    settings.append("MECH_COMPACT_FP_SPILL_PRIORITY=mech_compact_closed_v2@" + ",".join(offsets))
if args.replay:
    settings = [setting for setting in settings if not setting.startswith("MECH_INSPECT_FP_SPILL_CACHE=")]
with (stage / f"{label}.log").open("w") as log:
    run([stage / "emit-mirror", artifact / "program.mecb", native, *settings], cwd=lab,
        stdout=log, stderr=STDOUT, check=True)
allocator = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip"
                 "/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o")
with (native / "link.log").open("w") as log:
    run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
         lab / "fixture-host.o", lab / "fixture-mech.a", native / "program.o", allocator, "-o", native / "worker"],
        cwd=lab, stdout=log, stderr=STDOUT, check=True)
(native / "settings.txt").write_text("\n".join(settings) + "\n")
old_object = (artifact / "native/program.o").read_bytes()
old_worker = control.read_bytes()
object_data = (native / "program.o").read_bytes()
worker_data = (native / "worker").read_bytes()
pins = {
    "object_sha256": sha256(object_data).hexdigest(), "worker_sha256": sha256(worker_data).hexdigest(),
    "control_object_sha256": sha256(old_object).hexdigest(), "control_worker_sha256": sha256(old_worker).hexdigest(),
    "object_identical": object_data == old_object, "worker_identical": worker_data == old_worker,
}
(native / "pins.json").write_text(json.dumps(pins, indent=2) + "\n")
print(pins, flush=True)
if args.mode in ("compiler-control", "profiled-control"):
    assert object_data == old_object and worker_data == old_worker
if args.replay:
    paired = stage / "profiled-mirrors"
    assert object_data == (paired / "program.o").read_bytes()
    assert worker_data == (paired / "worker").read_bytes()
