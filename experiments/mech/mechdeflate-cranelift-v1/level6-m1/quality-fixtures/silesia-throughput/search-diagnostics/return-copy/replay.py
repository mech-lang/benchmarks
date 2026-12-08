"""Recreate a tested late parser rewrite from the exact qualified worker."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from subprocess import run
import sys
import tarfile


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=Path)
    cli.add_argument("variant")
    for name in ("base", "host", "runtime", "allocator"):
        cli.add_argument(f"--{name}", type=Path, required=True)
    args = cli.parse_args()
    output = args.directory.resolve()
    output.mkdir()
    with tarfile.open(Path(__file__).with_name("native-inputs.tar.gz")) as archive:
        archive.extractall(output, filter="data")
    pins = json.loads((output / "build-pins.json").read_text())
    expected = pins["variants"][args.variant]
    for key, name in (("object", "program.o"), ("worker", "worker")):
        assert digest(args.base / name) == pins["base"][key], key
    for key, identity in pins["link_inputs"].items():
        assert digest(getattr(args, key)) == identity, key
    for name, identity in pins["inputs"].items():
        assert digest(output / name) == identity, name

    python = [sys.executable, "-B"]
    before_dir = output / "original-parser"
    native = output / "native"
    transform = output / "transform.json"
    with transform.open("w") as stream:
        recipe = expected["recipe"]
        command = [*python, output / recipe, before_dir, args.base / "worker", output / "parent-summary.json",
                   native, output / "replace-region.py", output / "check-link.py", output / "liveness.py"]
        command.extend(output / item for item in expected.get("components", []))
        run(command, stdout=stream, check=True)
    assert transform.read_bytes() == (output / args.variant / "transform.json").read_bytes()
    before = (args.base / "program.o").read_bytes()
    locate = run_path(str(output / "replace-region.py"))["locate_sections_and_symbols"]
    text, _, _ = locate(before)
    layout = json.loads((output / "layout.json").read_text())
    start = text[2] + layout["body_offset"]
    original = (before_dir / "region.bin").read_bytes()
    candidate = (native / "region.bin").read_bytes()
    assert len(candidate) == len(original) and before[start:start + len(original)] == original
    assert (before_dir / "region.relocs").read_bytes() == (native / "region.relocs").read_bytes()
    obj = output / "program.o"
    worker = output / "worker"
    obj.write_bytes(before[:start] + candidate + before[start + len(candidate):])
    assert digest(obj) == expected["object"]
    run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
         args.host, args.runtime, obj, args.allocator, "-o", worker], check=True)
    assert digest(worker) == expected["worker"]
    with (output / "link-check.json").open("w") as stream:
        run([*python, output / "check-shift-only.py", args.base, output, transform, output / "layout.json",
             output / "replace-region.py", output / "check-anchor.py", output / "check-link.py"],
            stdout=stream, check=True)
    result = {"variant": args.variant, "object": digest(obj), "worker": digest(worker)}
    (output / "replay-hashes.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
