"""Same-worker CPU comparisons. One cold observation or repeated warm observations."""
import argparse
import json
import platform
import statistics
import subprocess
import tempfile
from datetime import datetime, timezone
from itertools import chain
from pathlib import Path

from fused import measure
from local import relative_error
from run import check, digest, file_digest
from upstream import PROGRAMS, evaluate, rows, study_nbody


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--driver", required=True, type=Path)
    parser.add_argument("--cfal", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--scale", nargs=2, type=int, required=True)
    parser.add_argument("--profile", nargs="+", choices=("strict", "fast"), default=["strict"])
    parser.add_argument("--samples", type=int, default=0, help="zero for one cold observation")
    parser.add_argument("--schedule", choices=["source", "auto"], default="auto")
    args = parser.parse_args()
    if args.schedule == "auto" and "fast" in args.profile:
        parser.error("the automatic stream requires the strict FP64 profile")
    n, steps = args.scale
    if (n < 1 or steps < 0 or args.samples < 0 or args.threads < 1
            or (args.schedule != "auto" and (n % 8 or args.threads > n//8))):
        parser.error("invalid input geometry or number of workers")
    path, expected_hash = PROGRAMS["nbody"]
    source = args.cfal / path
    if file_digest(source) != expected_hash:
        raise ValueError("wrong Futhark source")
    report = dict(schedule=args.schedule, started_utc=datetime.now(timezone.utc).isoformat(), system=platform.platform(),
                  reference="CFAL Futhark multicore", driver_sha256=file_digest(args.driver),
                  futhark_sha256=expected_hash, workers=args.threads, n=n, steps=steps,
                  timing="warm" if args.samples else "single cold call", runs=[])
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        exe = tmp/"futhark-multicore"
        subprocess.run(["futhark", "multicore", source, "-o", exe], check=True)
        case = study_nbody(exe, n, steps)
        data = case.inputs
        report["input_sha256"] = digest(json.dumps(data, sort_keys=True).encode())
        timing = tmp/"reference.times"
        options = ["--num-threads", str(args.threads), "-t", timing]
        if args.samples:
            options += ["-r", str(args.samples)]
        result = evaluate(exe, "main", steps, data["delta"], rows(data["P"]),
                          data["M"]["values"], options=options)
        case.expected = list(chain.from_iterable(result))
        times = [int(t) / 1e6 for t in timing.read_text().splitlines()]
        if len(times) != max(1, args.samples) or min(times) <= 0:
            raise ValueError("invalid reference timing")
        report["futhark_multicore_samples_seconds"] = times
        report["reference_output_sha256"] = digest(json.dumps(case.expected).encode())
        print("Futhark", statistics.mean(times), flush=True)
        for profile in args.profile:
            meta, result = measure(args.driver, tmp, case, args.samples, args.threads,
                                   1800, profile, args.schedule)
            mode = "array-aot" if args.schedule == "auto" else "aot-stream"
            row = dict(meta, profile=profile, mode=mode)
            try:
                error = check(case, result, max(1, args.samples), mode)
                samples = result["samples_seconds"]
                row.update(status="passed", cells=len(case.expected), max_abs_error=error,
                           output_sha256=digest(json.dumps(result["values"]).encode()),
                           samples_seconds=samples, mean_seconds=statistics.mean(samples),
                           futhark_relative_to_mech=statistics.mean(samples)/statistics.mean(times))
                if len(samples) > 1:
                    row.update(relative_standard_error=relative_error(samples),
                               futhark_relative_standard_error=relative_error(times))
            except ValueError as exc:
                row.update(status="failed", error=str(exc))
            print(profile, row.get("mean_seconds"), row.get("futhark_relative_to_mech"), row.get("error"), flush=True)
            report["runs"].append(row)
            args.output.write_text(json.dumps(report, indent=2) + "\n")
    if any(row["status"] != "passed" for row in report["runs"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
