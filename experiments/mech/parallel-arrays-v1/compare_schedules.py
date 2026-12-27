"""Optional repeat for high-variance Attention timings against a previous checkout."""
import argparse
import json
import platform
import statistics
import struct
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from local import relative_error
from run import ROOT, digest, file_digest

# Run each harness in its own checkout to avoid sharing Python module globals.
TRIAL = """
from pathlib import Path
import json, sys
from packed import execute
driver, folder, n, d, samples = sys.argv[1:]
result, _ = execute(Path(driver), Path(folder), int(n), int(d),
                    sys.stdin.buffer.read(), int(samples))
print(json.dumps(result))
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", type=Path, required=True, help="previous benchmark directory")
    parser.add_argument("--previous-driver", type=Path, required=True)
    parser.add_argument("--driver", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    old = json.loads((args.results/"packed-full.json").read_text())
    new = json.loads((args.results/"array-attention-full.json").read_text())
    versions = {"manual": (old, args.previous, args.previous_driver), "auto": (new, ROOT, args.driver)}
    for report, _, driver in versions.values():
        if (file_digest(driver) != report["driver_sha256"] or report["system"] != platform.platform()
                or report["threads"] != 1):
            raise ValueError("wrong driver or host")
    result = dict(system=new["system"], started_utc=datetime.now(timezone.utc).isoformat(),
                  workers=1, manual_driver_sha256=old["driver_sha256"], driver_sha256=new["driver_sha256"],
                  reason="relative standard error above 3% on either schedule", runs=[])
    for r in new["runs"]:
        prior, = [x for x in old["runs"] if x["case"] == r["case"]]
        if max(relative_error(x["samples_seconds"]) for x in (prior, r)) <= 0.03:
            continue
        n, d = r["shape"]
        payload = struct.pack("<f", 1.) * (3*n*d)
        if any(digest(payload) != x["input_sha256"] or x["status"] != "passed"
               or r["output_sha256"] != x["output_sha256"] for x in (prior, r)):
            raise ValueError("input or output mismatch")
        trials = []
        for mode in ("manual", "auto", "auto", "manual"):
            _, cwd, driver = versions[mode]
            with tempfile.TemporaryDirectory() as tmp:
                row = json.loads(subprocess.check_output(
                    [sys.executable, "-c", TRIAL, driver.resolve(), tmp, str(n), str(d), "3"],
                    cwd=cwd, input=payload, timeout=600))
            if (row["output_sha256"] != r["output_sha256"] or row["input_sha256"] != r["input_sha256"]
                    or len(row["samples_seconds"]) != 3 or min(row["samples_seconds"]) <= 0):
                raise ValueError("inconsistent trial")
            objects = row["objects"] if mode == "auto" else row["kernels"]
            expected = r["objects"] if mode == "auto" else prior["kernels"]
            for name in expected:
                if objects[name]["object_sha256"] != expected[name]["object_sha256"]:
                    raise ValueError(f"different native code for {name}")
            trials.append(dict(schedule=mode, worker_sha256=row["worker_sha256"],
                               samples_seconds=row["samples_seconds"]))
            print(r["case"], mode, statistics.mean(row["samples_seconds"]), flush=True)
        result["runs"].append(dict(case=r["case"], input_sha256=r["input_sha256"],
                                   output_sha256=r["output_sha256"], trials=trials))
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
