"""Verify and sample a disposable profiling copy on named fixtures."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import runpy
from shutil import copyfile
from subprocess import PIPE, Popen, check_output, run


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def profile(binary, case, calls, report):
    argv = [binary, case["input"], case["prefix"], str(case["capacity"])]
    with Popen(argv, stdin=PIPE, stdout=PIPE) as worker:
        try:
            assert worker.stdout.readline() == b"READY\n"
            worker.stdin.write(b"64\n")
            worker.stdin.flush()
            assert len(worker.stdout.readline().split()) == 2
            worker.stdin.write(f"{calls}\n".encode())
            worker.stdin.flush()
            run(["/usr/bin/sample", str(worker.pid), "2", "1", "-file", str(report)], check=True)
            elapsed, output = map(int, worker.stdout.readline().split())
            worker.stdin.write(b"0\n")
            worker.stdin.flush()
            assert worker.wait() == 0
        finally:
            if worker.poll() is None:
                worker.kill()
                worker.wait()
    return {"calls": calls, "elapsed_ns": elapsed, "output_bytes_with_prefix": output}


def main():
    cli = ArgumentParser(__doc__)
    cli.add_argument("fixture_index", type=Path)
    cli.add_argument("harness", type=Path)
    cli.add_argument("original", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--case", action="append", metavar="NAME=CALLS")
    args = cli.parse_args()
    helpers = runpy.run_path(str(Path(__file__).with_name("summarize-instruction-profile.py")))
    verify = runpy.run_path(str(args.harness))["verify"]
    args.destination.mkdir()
    binary = args.destination / "worker"
    copyfile(args.original, binary)
    binary.chmod(0o755)
    run(["/usr/bin/strip", str(binary)], check=True)
    original_text = helpers["native_text"](args.original)
    assert helpers["native_text"](binary) == original_text
    symbols = check_output(["/usr/bin/nm", str(binary)], text=True)
    assert "_mech_compact_closed_v2" not in symbols
    inputs = {row["name"]: row for row in json.loads(args.fixture_index.read_bytes())}
    pins = {"original_sha256": digest(args.original), "profile_sha256": digest(binary),
            "text_sha256": sha256(original_text).hexdigest(), "observations": {}}
    schedule = (("prefix-natural-4096", "104000"), ("prefix-natural-8192", "42000"))
    if args.case:
        schedule = tuple(value.split("=", 1) for value in args.case)
    for name, count in schedule:
        calls = int(count)
        assert calls > 0 and name not in pins["observations"]
        case = inputs[name]
        before = verify(case, {"original": args.original.resolve(), "copy": binary.resolve()})
        assert before["original"] == before["copy"]
        data = profile(binary.resolve(), case, calls, args.destination / f"{name}.sample.txt")
        assert data["output_bytes_with_prefix"] == case["prefix_bytes"] + before["copy"]["bytes"]
        pins["observations"][name] = {"measurements": data, "stream": before["copy"],
                                     "input_sha256": case["input_sha256"]}
    (args.destination / "pins.json").write_text(json.dumps(pins, indent=2) + "\n")


if __name__ == "__main__":
    main()
