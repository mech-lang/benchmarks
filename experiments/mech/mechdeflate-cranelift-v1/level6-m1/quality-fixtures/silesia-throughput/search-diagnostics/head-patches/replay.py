"""Rebuild a measured sparse-refill worker with the frozen link inputs."""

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
    cli.add_argument("--variant", choices=("patches", "early", "batched", "spans"), required=True)
    for key in ("base-artifact", "fixture-runtime", "allocator"):
        cli.add_argument(f"--{key}", required=True, type=Path)
    args = cli.parse_args()
    evidence = Path(__file__).resolve().parent
    report = json.loads((evidence / "summary.json").read_text())
    variant = report["runs"][args.variant]
    assert check_output(["rustc", "--version"], text=True).strip() == report["rustc"]
    assert check_output(["/usr/bin/clang", "--version"], text=True).splitlines()[0] == report["clang"]
    output = args.output.resolve()
    output.mkdir()
    source = output / "source"
    source.mkdir()
    with tarfile.open(evidence / "rebuild-inputs.tar.gz") as bundle:
        for item in bundle.getmembers():
            assert item.isfile() and not Path(item.name).is_absolute() and ".." not in Path(item.name).parts
        bundle.extractall(source)
    for file, pin in report["sources"].items():
        assert sha256((source / file).read_bytes()).hexdigest() == pin
    build = source / variant["chunk_code"] / "build.py"
    worker = output / "encoder"
    run([sys.executable, "-B", build, worker, *variant["compile_args"],
         "--base-artifact", args.base_artifact.resolve(), "--fixture-runtime", args.fixture_runtime.resolve(),
         "--allocator", args.allocator.resolve(), "--recorded-source-prefix", variant["recorded_source"]],
        check=True)
    pins = json.loads((worker / "build-pins.json").read_text())
    files = ("worker", "host", "frozen_library", "native_object", "paired")
    match = {name: {"sha256": pins[name], "identical": pins[name] == variant["build"][name]} for name in files}
    assert all(f["identical"] for f in match.values()), match
    (output / "verified-build.json").write_text(json.dumps(match, indent=2) + "\n")
    print(worker)


if __name__ == "__main__":
    main()
