"""Rebuild the native kernels and timing hosts from the evidence archive."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output, run
import tarfile


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--emitter", type=Path, required=True)
    args = cli.parse_args()
    report = Path(__file__).resolve().parent
    summary = json.loads((report / "summary.json").read_text())
    pins = summary["emission"]
    emitter = args.emitter.resolve()
    assert digest(emitter) == pins["emitter"]
    out = args.output.resolve()
    out.mkdir()
    inputs = out / "inputs"
    inputs.mkdir()
    with tarfile.open(report / "inputs.tar.gz") as tar:
        for member in tar.getmembers():
            path = Path(member.name)
            assert member.isfile() and not path.is_absolute() and ".." not in path.parts
        tar.extractall(inputs)
    for name, checksum in pins["inputs"].items():
        assert digest(inputs / name) == checksum
    checked = {"kernels": {}, "hosts": {}}
    for name, checksum in pins["native"].items():
        source = inputs / "native" / name
        compiled = out / name
        run([emitter, source / "input.clif", compiled, "lower-inspect"], check=True)
        for item in ("region.bin", "region.relocs"):
            assert (compiled / item).read_bytes() == (source / item).read_bytes()
        assert digest(compiled / "region.bin") == checksum
        checked["kernels"][name] = checksum
    assert check_output(["rustc", "--version"], text=True).strip() == summary["selective"]["rustc"]
    for label, source, crate, suffix in (
        ("selective", "pipeline.rs", "probe_pipeline", "pipeline"),
        ("halo", "pipeline-halo.rs", "probe_halo", "halo"),
    ):
        path = Path("probe-envelopes") / f"libprobe_{suffix}.dylib"
        run(["rustc", "--edition=2021", "--crate-type=cdylib", "-Copt-level=3", "-Cpanic=abort",
             f"--crate-name={crate}", str(path.parent / source), "-o", str(path)], cwd=inputs, check=True)
        actual = digest(inputs / path)
        checked["hosts"][label] = {"recorded": summary[label]["host"], "replayed": actual,
                                   "identical": actual == summary[label]["host"]}
    (out / "replay-hashes.json").write_text(json.dumps(checked, indent=2) + "\n")


if __name__ == "__main__":
    main()
