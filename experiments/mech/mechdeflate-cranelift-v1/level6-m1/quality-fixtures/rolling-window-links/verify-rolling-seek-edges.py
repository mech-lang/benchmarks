"""Exercise seek and match continuation across a rolling-index refill."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import runpy
from tempfile import TemporaryDirectory


def fixtures(margin):
    helper = runpy.run_path(str(Path(__file__).with_name("verify-predecessor-edges.py")))
    key = helper["key_from_hash"]
    for batch in (16384, 32768):
        for slot in sorted({batch - margin, batch * 2 - margin, 65536 - margin, 131072 - margin}):
            for delta in (-1, 0, 1):
                at = slot + delta
                for width in (8, 66, 258):
                    rng = Random(at * 4099 + width)
                    length = at + width + 521
                    raw = bytearray(rng.choices(b" abcdefghijklmnopqrstuvwxyz0123456789", k=length))
                    raw[17:161] = (b"marker abcde" * 12)
                    raw[0:8] = key(0x16001234) + b"stem"
                    raw[169:177] = key(0x00001234) + b"stem"
                    distance = (1, 31, 32767)[(at + width) % 3]
                    if distance > at:
                        distance = 31
                    source = at - distance
                    if width > distance:
                        seed = raw[source:at]
                        raw[at:at + width] = (seed * (width // distance + 1))[:width]
                    else:
                        raw[at:at + width] = raw[source:source + width]
                    yield f"{batch}-{at}-{width}", bytes(raw), (at, distance, width)


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("harness", type=Path)
    cli.add_argument("report", type=Path)
    cli.add_argument("workers", nargs="+", type=Path)
    cli.add_argument("--margin", type=int, default=64, choices=(64, 160))
    args = cli.parse_args()
    verify = runpy.run_path(str(args.harness))["verify"]
    workers = {worker.parent.name: worker.resolve() for worker in args.workers}
    assert len(workers) == len(args.workers) and len(workers) > 1
    rows = {}
    with TemporaryDirectory() as directory:
        input_path, prefix_path = (Path(directory) / name for name in ("data", "prefix"))
        for i, (name, data, match) in enumerate(fixtures(args.margin)):
            prefix = b"destination prefix" if i % 2 else b""
            input_path.write_bytes(data)
            prefix_path.write_bytes(prefix)
            fixture = {"name": name, "input": str(input_path), "prefix": str(prefix_path),
                       "input_bytes": len(data), "input_sha256": sha256(data).hexdigest(),
                       "prefix_bytes": len(prefix), "capacity": len(prefix) + (16 if i % 3 else 0)}
            outputs = verify(fixture, workers)
            expected = next(iter(outputs.values()))
            assert all(output == expected for output in outputs.values()), (name, outputs)
            rows[name] = {"input_sha256": fixture["input_sha256"], "inserted_match": match, "stream": expected}
    pins = {worker: sha256(path.read_bytes()).hexdigest() for worker, path in workers.items()}
    args.report.write_text(json.dumps({"workers": pins, "margin": args.margin, "checked": rows}, indent=2) + "\n")
    print(len(rows), "refill and ring reuse cases decoded with identical streams.", flush=True)


if __name__ == "__main__":
    main()
