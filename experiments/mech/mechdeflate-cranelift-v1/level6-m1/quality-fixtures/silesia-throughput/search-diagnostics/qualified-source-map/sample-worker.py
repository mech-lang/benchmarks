"""Capture native Level 6 CPU samples from a preloaded fixture worker."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from subprocess import PIPE, Popen, run


def main():
    parser = ArgumentParser(__doc__)
    for name in ("corpus", "worker", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--seconds", type=int, default=2)
    parser.add_argument("--input", action="append", nargs=2, required=True)
    args = parser.parse_args()

    corpus, worker = args.corpus.resolve(), args.worker.resolve()
    entries = json.loads((corpus / "corpus.json").read_text())["files"]
    output = args.output.resolve()
    output.mkdir(exist_ok=True)
    prefix = output / "empty-prefix"
    prefix.write_bytes(b"")
    rows = {}
    try:
        for name, count in args.input:
            assert name in entries
            source = corpus / name
            assert source.stat().st_size == entries[name]["bytes"]
            with Popen([worker, source, prefix, "0"], stdin=PIPE, stdout=PIPE, text=True) as proc:
                assert proc.stdout.readline().strip() == "READY"
                try:
                    proc.stdin.write("1\n")
                    proc.stdin.flush()
                    warm = proc.stdout.readline()
                    assert warm and int(warm.split()[0]) > 0
                    proc.stdin.write(f"{count}\n")
                    proc.stdin.flush()
                    sampled = run(["/usr/bin/sample", str(proc.pid), str(args.seconds), "1",
                                   "-file", str(output / f"{name}.sample.txt")],
                                  capture_output=True, text=True)
                    (output / f"{name}.log").write_text(sampled.stdout + sampled.stderr)
                    if sampled.returncode:
                        raise SystemExit(sampled.stderr.strip() or sampled.stdout.strip())
                    elapsed, length = map(int, proc.stdout.readline().split())
                    assert length == int(warm.split()[1])
                    rows[name] = {"input_sha256": entries[name]["sha256"], "calls": int(count),
                                  "elapsed_ns": elapsed, "compressed_bytes": length}
                    proc.stdin.write("0\n")
                    proc.stdin.flush()
                    assert proc.wait() == 0
                finally:
                    if proc.poll() is None:
                        proc.terminate()
                        proc.wait()
            print(name, rows[name], flush=True)
    finally:
        (output / "pins.json").write_text(json.dumps(
            {"worker_sha256": sha256(worker.read_bytes()).hexdigest(), "inputs": rows},
            indent=2) + "\n")


if __name__ == "__main__":
    main()
