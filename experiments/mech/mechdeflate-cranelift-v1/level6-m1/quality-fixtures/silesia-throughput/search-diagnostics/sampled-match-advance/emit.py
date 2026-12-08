"""Capture the qualified lowering or compile it with sampled block weights."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from shutil import copy2
from subprocess import STDOUT, run


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("capture", "sample-time", "flow-blend"))
    args = cli.parse_args()
    stage = Path(__file__).resolve().parent
    lab = stage.parent.parent
    pins = json.loads((stage / "source-build.json").read_text())
    base = Path(pins["artifact"])
    output = stage / args.mode
    output.mkdir()
    config = (base / "compiler.mcfg").read_text()
    bindings = "  legacy: [\n"
    assert config.count(bindings) == 1
    if args.mode == "capture":
        folder = output / "mapping"
        folder.mkdir()
        setting = ("MECH_COMPACT_ROUTE_DUMP", str(folder))
    else:
        path = stage / f"{args.mode}.json"
        assert path.is_file()
        setting = ("MECH_COMPACT_PHASE_REGISTER_WEIGHTS", f"mech_compact_closed_v2@{path}")
    copy2(base / "fragment.mec", output / "fragment.mec")
    (output / "program.mecb").symlink_to(base / "program.mecb")
    setting_line = f'    {{ name: "{setting[0]}" value: "{setting[1]}" }}\n'
    config = config.replace(bindings, bindings + setting_line)
    (output / "compiler.mcfg").write_text(config)
    driver = Path(pins["compiler_driver"])
    native = output / "native"
    with (output / "emit.log").open("w") as log:
        run(["python3", "-B", driver.parent / "emit.py", output, native, "--driver", driver],
            cwd=lab, stdout=log, stderr=STDOUT, check=True)
    suite = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip")
    allocator = suite / "direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o"
    worker = output / "worker"
    with (output / "link.log").open("w") as log:
        run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
             lab / "fixture-host.o", lab / "fixture-mech.a", native / "program.o", allocator,
             "-o", worker], cwd=lab, stdout=log, stderr=STDOUT, check=True)
    identity = {
        "source": output / "fragment.mec",
        "source_control": Path(pins["source"]),
        "driver": driver,
        "settings": output / "compiler.mcfg",
        "canonical": output / "program.mecb",
        "program": native / "program.o",
        "worker": worker,
        "control": Path(pins["qualified_worker"]),
        "unweighted_source_worker": Path(pins["worker"]),
    }
    result = {key: digest(file) for key, file in identity.items()}
    (output / "build-pins.json").write_text(json.dumps(result, indent=2) + "\n")
    print(args.mode, result["worker"], result["worker"] == result["unweighted_source_worker"], flush=True)


if __name__ == "__main__":
    main()
