from pathlib import Path
import json
import subprocess
import sys
import time


inventory, actor, output = map(Path, sys.argv[1:4])
calls = {"prefix-natural-1048576": 100, "prefix-natural-65537": 1600}
output.mkdir()
for case in json.loads(inventory.read_text()):
    name = case["name"]
    if name not in calls:
        continue
    directory = output / name
    directory.mkdir()
    args = [actor, case["input"], case["prefix"], str(case["capacity"])]
    with subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as worker:
        assert worker.stdout.readline() == b"READY\n", name
        worker.stdin.write(b"2\n")
        worker.stdin.flush()
        verify = worker.stdout.readline().split()
        assert len(verify) == 2
        with (directory / "sample.log").open("wb") as log, subprocess.Popen(
            ["/usr/bin/sample", str(worker.pid), "1", "1", "-file", directory / "profile.sample"],
            stderr=log,
            stdout=log,
        ) as sampler:
            time.sleep(0.1)
            worker.stdin.write(f"{calls[name]}\n".encode())
            worker.stdin.flush()
            assert sampler.wait() == 0, name
        fields = worker.stdout.readline().split()
        assert len(fields) == 2 and fields[1] == verify[1]
        worker.stdin.write(b"0\n")
        worker.stdin.flush()
        assert worker.wait() == 0
        (directory / "details.json").write_text(json.dumps({
            "fixture": name,
            "calls": calls[name],
            "stream_length": int(fields[1]),
        }, indent=2) + "\n")
