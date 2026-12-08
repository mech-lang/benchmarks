"""Replay the search-limit and vector refill changes against the frozen M1 build."""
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
    for key, name in (("worker", "worker"), ("object", "program.o")):
        assert digest(args.base / name) == pins["base"][key], key
    for name, identity in pins["link_inputs"].items():
        assert digest(getattr(args, name)) == identity, name
    for name, identity in pins["inputs"].items():
        assert digest(output / name) == identity, name

    python = [sys.executable, "-B"]
    result = output / "variant"
    transform = output / "transform.json"
    variant_arguments = list(expected["arguments"])
    if expected["vector_refill"]:
        variant_arguments += ["--vector-refill", output / "refill-vector.bin"]
    with transform.open("w") as stream:
        run([*python, output / "rewrite-search-limits.py", args.base, output / "original-parser",
             output / "original-refill", output / "parent-summary.json", output / "layout.json",
             result, output / "replace-region.py", output / "check-link.py", output / "check-anchor.py",
             output / "liveness.py", output / "proof", *variant_arguments], stdout=stream, check=True)
    assert transform.read_bytes() == (output / args.variant / "transform.json").read_bytes()
    obj, worker = result / "program.o", result / "worker"
    assert digest(obj) == expected["object"]
    run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
         args.host, args.runtime, obj, args.allocator, "-o", worker], check=True)
    assert digest(worker) == expected["worker"]
    with (output / "link-check.json").open("w") as stream:
        run([*python, output / "check-shift-only.py", args.base, result, transform, output / "layout.json",
             output / "replace-region.py", output / "check-anchor.py", output / "check-link.py"],
            stdout=stream, check=True)
    row = {"variant": args.variant, "object": digest(obj), "worker": digest(worker)}
    refill = result / "refill-native"
    if refill.is_dir():
        w = output / "witness"
        run([*python, w / "witness-uniform-prefix.py", w / "check-refill.py", w / "check-fill.py",
             refill, output / "refill-witness"], check=True)
        row["refill_code"] = digest(refill / "region.bin")
    (output / "replay-hashes.json").write_text(json.dumps(row, indent=2) + "\n")
    print(json.dumps(row, indent=2))


if __name__ == "__main__":
    main()
