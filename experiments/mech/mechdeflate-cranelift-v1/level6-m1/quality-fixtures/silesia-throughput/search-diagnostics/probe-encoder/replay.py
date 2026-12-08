"""Rebuild the two-probe dispatch experiment with its frozen link inputs."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output, run
import sys
import tarfile


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    for name in ("base-artifact", "fixture-runtime", "allocator"):
        cli.add_argument(f"--{name}", required=True, type=Path)
    cli.add_argument("--count", action="store_true")
    args = cli.parse_args()
    evidence = Path(__file__).resolve().parent
    summary = json.loads((evidence / "summary.json").read_text())
    assert check_output(["rustc", "--version"], text=True).strip() == summary["rustc"]
    assert check_output(["/usr/bin/clang", "--version"], text=True).splitlines()[0] == summary["clang"]
    output = args.output.resolve()
    output.mkdir()
    source = output / "source"
    source.mkdir()
    with tarfile.open(evidence / "inputs.tar.gz") as archive:
        for item in archive.getmembers():
            assert item.isfile() and not item.name.startswith("/") and ".." not in Path(item.name).parts
        archive.extractall(source)
    for name, checksum in summary["source_inputs"].items():
        assert sha256((source / name).read_bytes()).hexdigest() == checksum
    build = source / "silesia-throughput/probe-encoder-lazy/build.py"
    run([sys.executable, "-B", build, output / "encoder", "--lazy", "--dispatch",
         "--base-artifact", args.base_artifact.resolve(), "--fixture-runtime", args.fixture_runtime.resolve(),
         "--allocator", args.allocator.resolve(), "--recorded-source-prefix", summary["rust_recorded_source_prefix"],
         *(["--count"] if args.count else [])], check=True)
    print(output / "encoder/build-pins.json")


if __name__ == "__main__":
    main()
