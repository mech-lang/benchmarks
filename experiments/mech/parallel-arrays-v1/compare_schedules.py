"""Repeat matched Mech schedules, alternating which implementation runs first."""
import argparse
import json
import math
import platform
import statistics
import struct
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from local import relative_error
from nbody_report import STUDY
from run import ROOT, digest, file_digest
from upstream import PROGRAMS, compile_reference, study_nbody

ORDER = ("manual", "auto", "auto", "manual")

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

# The retired worker stays in the previous checkout. Only transfer the same
# input dictionary used by the current harness and return hashes and timing.
MANUAL_NBODY = """
from pathlib import Path
import json, sys
from cases import Case
from fused import compile_pair, run
from run import digest, file_digest
driver, folder = map(Path, sys.argv[1:])
case = Case("nbody", "repeat", json.load(sys.stdin), [])
worker, objects = compile_pair(driver, folder, "strict", "destination")
row = run(worker, case, 0, 4, 600)
print(json.dumps(dict(objects=objects, worker_sha256=file_digest(worker),
                      output_sha256=digest(json.dumps(row["values"]).encode()),
                      samples_seconds=row["samples_seconds"])))
"""


def matched_nbody(data, n, system, inputs, mode):
    """Match a full four-worker result to its study input and exact reference."""
    row, = data["runs"]
    schedule = "destination" if mode == "manual" else "auto"
    if (data["system"] != system or data["workers"] != 4
            or (data["n"], data["steps"]) != (n, STUDY[n])
            or data["schedule"] != schedule or data["timing"] != "single cold call"
            or data["input_sha256"] != inputs or data["futhark_sha256"] != PROGRAMS["nbody"][1]
            or row["profile"] != "strict" or row["status"] != "passed"
            or row["cells"] != 3*n or row["max_abs_error"] != 0
            or row["output_sha256"] != data["reference_output_sha256"]):
        raise ValueError(f"unmatched reference for {mode} {n}")
    return row


def repeat_nbody(args):
    """Recompute full inputs in both orders, with one cold call per process."""
    from array_cpu import nbody

    result = dict(system=platform.platform(), started_utc=datetime.now(timezone.utc).isoformat(),
                  workers=4, profile="strict", timing="single cold call",
                  manual_driver_sha256=file_digest(args.previous_driver),
                  driver_sha256=file_digest(args.driver), runs=[])
    with tempfile.TemporaryDirectory() as work:
        exe = compile_reference(args.nbody, "nbody", Path(work))
        for n, steps in STUDY.items():
            case = study_nbody(exe, n, steps)
            payload = json.dumps(case.inputs, sort_keys=True, allow_nan=False).encode()
            inputs = digest(payload)
            expected = {}
            for mode, prefix in (("manual", "repeat"), ("auto", "array")):
                data = json.loads((args.results / f"{prefix}-{n}.json").read_text())
                expected[mode] = matched_nbody(data, n, result["system"], inputs, mode)
            reference = expected["auto"]["output_sha256"]
            if expected["manual"]["output_sha256"] != reference:
                raise ValueError("different archived positions")
            trials = []
            for mode in ORDER:
                with tempfile.TemporaryDirectory() as tmp:
                    if mode == "manual":
                        trial = json.loads(subprocess.check_output(
                            [sys.executable, "-c", MANUAL_NBODY, args.previous_driver.resolve(), tmp],
                            cwd=args.previous, input=payload, timeout=660))
                    else:
                        meta, observed = nbody(args.driver, Path(tmp), case, 0, 4, 600)
                        trial = dict(objects=meta["objects"], worker_sha256=meta["worker_sha256"],
                                     output_sha256=digest(json.dumps(observed["values"]).encode()),
                                     samples_seconds=observed["samples_seconds"])
                if trial["objects"] != expected[mode]["objects"] or trial["output_sha256"] != reference:
                    raise ValueError(f"different native code or positions for {mode} {n}")
                seconds, = trial["samples_seconds"]
                if not math.isfinite(seconds) or seconds <= 0:
                    raise ValueError("invalid N-body time")
                trials.append(dict(schedule=mode, worker_sha256=trial["worker_sha256"],
                                   samples_seconds=[seconds]))
                print(n, mode, seconds, flush=True)
            result["runs"].append(dict(n=n, steps=steps, input_sha256=inputs,
                                       output_sha256=reference, trials=trials))
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", type=Path, required=True, help="previous benchmark directory")
    parser.add_argument("--previous-driver", type=Path, required=True)
    parser.add_argument("--driver", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--nbody", type=Path, metavar="CFAL",
                        help="repeat all full N-body sizes using inputs from this CFAL checkout")
    args = parser.parse_args()
    if args.nbody:
        return repeat_nbody(args)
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
        for mode in ORDER:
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
