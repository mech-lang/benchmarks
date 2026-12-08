"""Rebuild both full encoder candidates from the saved Cranelift input."""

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
    for name in ("emitter", "host", "runtime", "allocator"):
        cli.add_argument(f"--{name}", type=Path, required=True)
    args = cli.parse_args()
    report = Path(__file__).resolve().parent
    summary = json.loads((report / "summary.json").read_text())
    pins = summary["pins"]
    assert digest(args.emitter) == pins["emitter"]
    for name, checksum in pins["link_inputs"].items():
        assert digest(getattr(args, name)) == checksum
    out = args.output.resolve()
    out.mkdir()
    package = out / "source"
    package.mkdir()
    with tarfile.open(report / "native-inputs.tar.gz") as bundle:
        for member in bundle.getmembers():
            path = Path(member.name)
            assert member.isfile() and not path.is_absolute() and ".." not in path.parts
        bundle.extractall(package)
    for path, checksum in pins["inputs"].items():
        assert digest(package / path) == checksum
    stage = package / "literal-batch-native"
    original = json.loads((stage / "starting-qualification.json").read_text())
    parent = package / "frozen-worker"
    original.update(artifact=str(parent), refill_native=str(package / "pinned-refill"))
    (stage / "starting-qualification.json").write_text(json.dumps(original, indent=2) + "\n")
    native = out / "native"
    run([args.emitter, stage / "bounded-run.clif", native, "inspect"], check=True)
    assert digest(native / "region.bin") == pins["leaf_code"]
    assert not (native / "region.relocs").read_bytes()
    results = {}
    for mode, build_pins in pins["variants"].items():
        target = out / mode
        flags = ["--reuse-admission"] if mode == "reused-admission" else []
        run(["python3", "-B", stage / "build-worker.py", target, "--native", native, "--direct-only", *flags],
            check=True)
        run(["/usr/bin/clang", "-arch", "arm64", "-mmacosx-version-min=15.0", "-Wl,-dead_strip",
             args.host, args.runtime, target / "program.o", args.allocator, "-o", target / "worker"], check=True)
        assert digest(target / "program.o") == build_pins["object"]
        assert digest(target / "worker") == build_pins["worker"]
        with (target / "linked.json").open("w") as stream:
            run(["python3", "-B", package / "short-numeric-phase/check-shift-only.py",
                 parent, target, target / "transform.json",
                 package / "hot-output-appends/hot-coalesced-count-update/object-report.json",
                 package / "parser-spill-attribution/replay/replace-region.py",
                 package / "linear-history-refill/check-anchor.py",
                 package / "guarded-history-fill/check-link.py"], check=True, stdout=stream)
        results[mode] = {**build_pins, "layout": json.loads((target / "linked.json").read_text())}
    (out / "replay-hashes.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
