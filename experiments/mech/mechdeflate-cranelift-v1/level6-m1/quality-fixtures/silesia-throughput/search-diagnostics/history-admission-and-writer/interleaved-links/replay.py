"""Re-emit a packed-history test worker from its pinned canonical program."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from subprocess import STDOUT, run


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("artifact", type=Path)
    cli.add_argument("output", type=Path)
    for name in ("driver", "host", "runtime", "allocator"):
        cli.add_argument(f"--{name}", type=Path, required=True)
    args = cli.parse_args()
    out = args.output
    out.mkdir()
    pins = json.loads((args.artifact / "build-pins.json").read_text())
    checks = {name: getattr(args, name) for name in ("driver", "host", "runtime", "allocator")}
    checks.update({"program": args.artifact / "program.mecb", "settings": args.artifact / "compiler.mcfg"})
    for name, path in checks.items():
        assert sha256(path.read_bytes()).hexdigest() == pins[name], name
    emit = Path(__file__).with_name("emit.py")
    native = out / "native"
    with (out / "emit.log").open("w") as log:
        run(["python3", "-B", emit, args.artifact, native, "--driver", args.driver],
            check=True, stdout=log, stderr=STDOUT)
    obj, worker = native / "program.o", out / "worker"
    with (out / "link.log").open("w") as log:
        run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
             args.host, args.runtime, obj, args.allocator, "-o", worker],
            check=True, stdout=log, stderr=STDOUT)
    checks.update({"object": obj, "worker": worker})
    result = {name: sha256(path.read_bytes()).hexdigest() for name, path in checks.items()}
    assert all(digest == pins[name] for name, digest in result.items()), result
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
