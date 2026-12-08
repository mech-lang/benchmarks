"""Compare the tagged read loop and its error boundary across builds."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
from subprocess import run
import json

stage = Path(__file__).resolve().parent
modes = ("control", "finite", "finite-fold")
workers = {mode: stage / mode / "native/worker" for mode in modes}
cases = []
counts = Counter()
source, prefix = (stage / name for name in ("input", "prefix"))
for size in range(14):
    data = bytes((31 * i + 17) % 256 for i in range(size))
    source.write_bytes(data)
    for start in sorted({0, 1, max(0, size - 1), size, 255}):
        for steps in (0, 1, 3, 10):
            argument = bytes((start, steps))
            prefix.write_bytes(argument)
            values = [run([worker, source, prefix, "64", "--verify"], capture_output=True)
                      for worker in workers.values()]
            reference = values[0]
            assert all((item.returncode, item.stdout, item.stderr) ==
                       (reference.returncode, reference.stdout, reference.stderr) for item in values)
            word = 0
            failure = False
            for position in range(start, start + steps):
                if position >= len(data):
                    failure = True
                    break
                if data[position] == 17:
                    word += 257
                    break
                word += data[position]
            if failure:
                assert reference.returncode != 0 and not reference.stdout
                counts["same_bounds_failure"] += 1
            else:
                assert reference.returncode == 0 and reference.stdout == argument + word.to_bytes(8, "little")
                counts["same_success"] += 1
            cases.append({"size": size, "start": start, "steps": steps, "status": reference.returncode,
                          "bytes": reference.stdout.hex(), "stderr": reference.stderr.decode()})
(stage / "results.json").write_text(json.dumps({
    "worker_sha256": {mode: sha256(worker.read_bytes()).hexdigest() for mode, worker in workers.items()},
    "counts": dict(counts),
    "cases": cases,
}, indent=2) + "\n")
print(dict(counts))
