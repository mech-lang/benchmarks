"""Emit entry-view trials with the fixed Cranelift source and build policy."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import re
import subprocess


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("stage", type=Path)
    parser.add_argument("bytecode", type=Path)
    parser.add_argument("profile", type=Path)
    parser.add_argument("mode", choices=("control", "typed", "checked"))
    parser.add_argument("output", type=Path)
    parser.add_argument("--link", action="store_true")
    args = parser.parse_args()
    configuration = args.profile.read_text()
    settings = [f"{key}={value}" for key, value in re.findall(r'\{ name: "([A-Z0-9_]+)" value: "([^"]*)" \}', configuration)]
    assert len(settings) == configuration.count("{ name:")
    if args.mode != "control":
        settings.append(f"MECH_COMPACT_BORROW_ENTRY_BYTE_VIEWS={args.mode}")
    args.output.mkdir()
    artifact = args.output / "native"
    (args.output / "settings.txt").write_text("\n".join(settings) + "\n")
    with (args.output / "emit.log").open("w") as log:
        subprocess.run([args.stage / "emit-views", args.bytecode, artifact, *settings],
                       stdout=log, stderr=subprocess.STDOUT, check=True)
    obj = artifact / "program.o"
    print(args.mode, sha256(obj.read_bytes()).hexdigest())
    with (args.output / "emit.log").open() as log:
        for line in log:
            if line.startswith("compact entry byte views:"):
                print(line.rstrip())
    if args.link:
        allocator = Path("/Users/coreymontella/.codex/worktrees/mech-native-route-stabilization.4xX2Ip/direct-m1-closeout/experiments/mech/mechdeflate-cranelift-v1/support/mimalloc-2.1.7.o")
        worker = artifact / "worker"
        subprocess.run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
                        "fixture-host.o", "fixture-mech.a", obj, allocator, "-o", worker], check=True)
        print("worker", sha256(worker.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
