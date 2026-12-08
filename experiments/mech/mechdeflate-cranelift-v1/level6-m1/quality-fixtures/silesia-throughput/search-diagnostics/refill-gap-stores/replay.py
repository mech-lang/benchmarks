"""Rebuild an M1 packed history refill from the pinned qualified worker."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run
import sys
import tarfile


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("variant")
    for name in ("base", "host", "runtime", "allocator"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir()
    with tarfile.open(Path(__file__).with_name("native-inputs.tar.gz")) as archive:
        archive.extractall(output, filter="data")
    pins = json.loads((output / "build-pins.json").read_text())
    recipe = pins["variants"][args.variant]
    for key, name in (("worker", "worker"), ("object", "program.o")):
        assert digest(args.base / name) == pins["base"][key], key
    for name, identity in pins["link_inputs"].items():
        assert digest(getattr(args, name)) == identity, name
    for name, identity in pins["inputs"].items():
        assert digest(output / name) == identity, name

    python = [sys.executable, "-B"]
    variant = output / "variant"
    with (output / "transform.json").open("w") as stream:
        run([*python, output / "pack-refill-gaps.py", str(recipe["width"]), args.base, output / "original-kernel",
             output / "layout.json", variant, output / "replace-region.py", output / "check-anchor.py",
             output / "check-link.py", "--schedule", recipe["schedule"]], stdout=stream, check=True)
    assert (output / "transform.json").read_bytes() == (output / args.variant / "transform.json").read_bytes()
    obj = variant / "program.o"
    worker = variant / "worker"
    assert digest(obj) == recipe["object"]
    run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
         args.host, args.runtime, obj, args.allocator, "-o", worker], check=True)
    assert digest(worker) == recipe["worker"]
    with (output / "link-check.json").open("w") as stream:
        run([*python, output / "check-kernel-only.py", args.base / "program.o", obj,
             args.base / "worker", worker, variant / "native/region.bin", output / "layout.json",
             variant / "kernel-layout.json", output / "check-anchor.py", output / "replace-region.py",
             output / "check-link.py"], stdout=stream, check=True)
    result = {"variant": args.variant, "object": digest(obj), "worker": digest(worker)}
    (output / "replay-hashes.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
