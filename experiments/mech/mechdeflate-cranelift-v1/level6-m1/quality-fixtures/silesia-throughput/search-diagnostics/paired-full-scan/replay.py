"""Re-emit every measured Cranelift kernel and check its exact bytes."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run
import tarfile


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--emitter", type=Path, required=True)
    args = cli.parse_args()
    report = Path(__file__).resolve().parent
    pins = json.loads((report / "summary.json").read_text())["emission"]
    assert digest(args.emitter) == pins["emitter"]
    destination = args.output.resolve()
    destination.mkdir()
    source = destination / "input"
    source.mkdir()
    with tarfile.open(report / "native-inputs.tar.gz") as bundle:
        for member in bundle.getmembers():
            path = Path(member.name)
            assert member.isfile() and not path.is_absolute() and ".." not in path.parts
        bundle.extractall(source)
    for name, checksum in pins["files"].items():
        assert digest(source / name) == checksum
    result = {}
    for name, job in pins["jobs"].items():
        recorded = source / "recorded" / name
        native = destination / name
        run([args.emitter, recorded / "input.clif", native, job["mode"]], check=True)
        for filename in ("region.bin", "region.relocs"):
            assert (native / filename).read_bytes() == (recorded / filename).read_bytes()
        result[name] = digest(native / "region.bin")
        assert result[name] == job["native"]
    (destination / "replay-hashes.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
