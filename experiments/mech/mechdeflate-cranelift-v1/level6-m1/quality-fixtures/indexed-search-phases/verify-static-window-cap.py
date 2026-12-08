"""Verify the experimental pre-index bound on both sides of 1 MiB."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("harness", type=Path)
    cli.add_argument("report", type=Path)
    cli.add_argument("workers", nargs="+", type=Path)
    args = cli.parse_args()
    actors = {worker.parent.name: worker.resolve() for worker in args.workers}
    assert len(actors) == len(args.workers) and len(actors) > 1
    verify = runpy.run_path(str(args.harness))["verify"]
    generate = runpy.run_path(str(Path(__file__).with_name("verify-medium-workers.py")))["generate"]
    rows = {}
    with TemporaryDirectory() as directory:
        input_path, prefix_path = (Path(directory) / name for name in ("data", "prefix"))
        for length in (1048575, 1048576, 1048577):
            for seed in (0, 4, 7):
                raw = generate(length, seed)
                prefix = b"preset prefix" if seed else b""
                input_path.write_bytes(raw)
                prefix_path.write_bytes(prefix)
                name = f"{length}-{seed}"
                case = {"name": name, "input": str(input_path), "prefix": str(prefix_path),
                        "input_bytes": length, "input_sha256": sha256(raw).hexdigest(),
                        "prefix_bytes": len(prefix), "capacity": len(prefix) + (16 if seed else 0)}
                actual = verify(case, actors)
                assert all(stream == next(iter(actual.values())) for stream in actual.values()), (name, actual)
                rows[name] = {"input_sha256": case["input_sha256"], "stream": next(iter(actual.values()))}
    pins = {name: sha256(worker.read_bytes()).hexdigest() for name, worker in actors.items()}
    args.report.write_text(json.dumps({"workers": pins, "checked": rows}, indent=2) + "\n")
    print(len(rows), "cap tests reproduced the frozen encoder's streams", flush=True)


if __name__ == "__main__":
    main()
