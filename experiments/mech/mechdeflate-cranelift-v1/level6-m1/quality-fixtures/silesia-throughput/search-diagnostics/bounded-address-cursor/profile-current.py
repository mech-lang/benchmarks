"""Collect instruction samples from symbol-stripped copies of pinned workers."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
from runpy import run_path
from shutil import copyfile
from subprocess import DEVNULL, PIPE, Popen, run

stage = Path(__file__).resolve().parent
lab = stage.parent.parent
bench = lab.parent / "benchmarks/experiments/mech/mechdeflate-cranelift-v1/level6-m1"
helpers = run_path(str(lab / "quality-round/summarize-instruction-profile.py"))
verify = run_path(str(bench / "fixture-parity/measure.py"))["verify"]
roots = {
    "mech": Path(json.loads((stage.parent / "latest-qualified.json").read_text())["worker"]),
    "libdeflate": lab / "libdeflate",
    "four-predecessors": stage.parent / "reference-four-exact/worker",
}
parser = ArgumentParser(description=__doc__)
parser.add_argument("corpus", type=Path)
parser.add_argument("--role", nargs="+", choices=roots, default=list(roots))
parser.add_argument("--file", nargs="+")
args = parser.parse_args()
corpus = args.corpus.resolve()
manifest = (corpus / "corpus.json").read_bytes()
assert sha256(manifest).hexdigest() == "43a4bd756c15eb336f7adba9d0b3a3764efbc8d3cd6ab91d505f3827a03aad67"
files = json.loads(manifest)["files"]
prefix = stage / "empty-prefix"
prefix.write_bytes(b"")

for role in args.role:
    folder = stage / role
    folder.mkdir()
    source = roots[role]
    worker = folder / "worker"
    copyfile(source, worker)
    worker.chmod(0o755)
    run(["/usr/bin/strip", worker], check=True)
    original_code = helpers["native_text"](source)
    assert helpers["native_text"](worker) == original_code
    pins = {
        "original_sha256": sha256(source.read_bytes()).hexdigest(),
        "stripped_sha256": sha256(worker.read_bytes()).hexdigest(),
        "text_sha256": sha256(original_code).hexdigest(),
        "inputs": {},
    }
    for name in args.file or files:
        info = files[name]
        case = {"name": name, "input": str(corpus / name), "prefix": str(prefix),
                "prefix_bytes": 0, "capacity": 0, "input_bytes": info["bytes"], "input_sha256": info["sha256"]}
        records = verify(case, {"original": source.resolve(), "profile": worker.resolve()})
        stream = records["original"]
        assert stream == records["profile"]
        with Popen([worker, case["input"], prefix, "0"], stdin=PIPE, stdout=PIPE, stderr=DEVNULL) as proc:
            try:
                assert proc.stdout.readline() == b"READY\n"
                proc.stdin.write(b"1\n")
                proc.stdin.flush()
                elapsed, size = map(int, proc.stdout.readline().split())
                assert elapsed > 0 and size == stream["bytes"]
                # The process stays in the encoder for the sampling interval.
                proc.stdin.write(b"512\n")
                proc.stdin.flush()
                with (folder / f"{name}.log").open("w") as log:
                    run(["/usr/bin/sample", str(proc.pid), "2", "1", "-file",
                         folder / f"{name}.sample.txt"], stdout=log, stderr=log, check=True)
                pins["inputs"][name] = {"verification": stream, "input_sha256": info["sha256"]}
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    proc.wait()
        (folder / "pins.json").write_text(json.dumps(pins, indent=2) + "\n")
        print(role, name, flush=True)
