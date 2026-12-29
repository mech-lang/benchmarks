"""Check ordinary Mech sources with the canonical numeric qualification driver."""
import argparse
import hashlib
import json
import math
import os
import platform
import signal
import statistics
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from cases import nbody_case, initial_bodies, smoke_cases
from portability import datasets
from upstream import PROGRAMS, compile_reference, nbody_result, study_nbody

ROOT = Path(__file__).resolve().parent
KERNELS = ("nbody", "multigrid", "attention", "quickhull")
VARIANTS = {"nbody-symmetric": "nbody", "attention-f32": "attention",
            "quickhull-recursive": "quickhull"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def check(case, result, samples, mode, program=None):
    if result.get("status") != "ok":
        raise ValueError(result.get("error", "driver did not return ok"))
    if result.get("mode") != mode:
        raise ValueError(f"unexpected execution mode {result.get('mode')}")
    element = "u64" if case.kernel == "quickhull" else "f32" if program == "attention-f32" else "f64"
    if result.get("element") != element:
        raise ValueError(f"expected {element}, received {result.get('element')}")
    values = result["values"]
    if len(values) != len(case.expected):
        raise ValueError(f"expected {len(case.expected)} values, received {len(values)}")
    shape = {"nbody": "P", "attention": "Q"}.get(case.kernel)
    if shape and result.get("shape") != case.inputs[shape]["shape"]:
        raise ValueError(f"unexpected result geometry {result.get('shape')}")
    if case.kernel == "quickhull" and result.get("shape") != [1, len(values)]:
        raise ValueError(f"unexpected hull geometry {result.get('shape')}")
    if case.kernel == "multigrid" and ("shape" not in result or result["shape"] is not None):
        raise ValueError("expected a scalar residual")
    tol = {"u64": 0.0, "f64": 1e-12, "f32": 2e-6}[element]
    if case.kernel == "nbody" and case.inputs["iterations"]["u64"] < 2:
        tol = 0.0  # Initial velocity is zero. Even a one-ULP input change matters.
    for i, (actual, expected) in enumerate(zip(values, case.expected)):
        if (type(actual) not in (int, float) or not math.isfinite(actual)
                or not math.isclose(actual, expected, rel_tol=tol, abs_tol=tol)):
            raise ValueError(f"cell {i}: got {actual!r}, expected {expected}")
    times = result.get("samples_seconds", [])
    if len(times) != samples or any(type(t) not in (float, int) or t <= 0 or not math.isfinite(t)
                                   for t in times):
        raise ValueError("missing or invalid timing sample")
    return max(abs(x - y) for x, y in zip(values, case.expected))


def invoke(command, timeout, tmp):
    # Report the entire driver's peak, including the compiler and JSON. Never
    # substitute this process's RSS or a previous child's high water mark.
    usage = Path(tmp) / "usage"
    if platform.system() == "Darwin":
        command = ["/usr/bin/time", "-l", "-o", usage, *command]
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          text=True, start_new_session=True) as child:
        try:
            stdout, stderr = child.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            if os.name == "posix":
                os.killpg(child.pid, signal.SIGKILL)
            else:
                child.kill()
            child.communicate()
            raise
        if child.returncode:
            raise ValueError(f"driver exit {child.returncode}: {stderr[-500:]}")
    rss = None
    if usage.exists():
        rss = next(int(line.split()[0]) for line in usage.read_text().splitlines()
                   if "maximum resident set size" in line)
    return json.loads(stdout), rss


def measure(driver, case, samples, resident, timeout, program=None, reference=None):
    program = program or case.kernel
    source = ROOT / (program + ".mec")
    data = json.dumps(case.inputs, allow_nan=False, sort_keys=True).encode()
    mode = "resident-check" if resident else "verified-warm"
    row = dict(kernel=case.kernel, program=program, case=case.name, mode=mode, input_sha256=digest(data),
               source_sha256=digest(source.read_bytes()),
               sloc=sum(bool(line.split("--")[0].strip()) for line in source.read_text().splitlines()))
    with tempfile.TemporaryDirectory() as tmp:
        inputs = Path(tmp) / "inputs.json"
        inputs.write_bytes(data)
        cmd = [driver, source, inputs, str(samples), mode]
        reference_times = []
        try:
            result, row["driver_peak_rss_bytes"] = invoke(cmd, timeout, tmp)
            if reference is not None and result.get("status") == "ok":
                case.expected, reference_times = nbody_result(reference, case.inputs, samples)
            row["max_abs_error"] = check(case, result, samples, mode, program)
        except (ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
            return dict(row, status="failed", error=str(error)[:1000])
    row.update(status="passed", cells=len(result["values"]), shape=result.get("shape"),
               output_sha256=digest(json.dumps(result["values"], allow_nan=False).encode()))
    for key in ("catalog_seconds", "frontend_seconds", "native_seconds", "samples_seconds",
                "work_cap", "work", "transport_bytes", "element"):
        if key in result:
            row[key] = result[key]
    if samples:
        times = result["samples_seconds"]
        row["mean_seconds"] = statistics.mean(times)
        row["median_seconds"] = statistics.median(times)
        if reference_times:
            row["futhark_c_samples_seconds"] = reference_times
        if program == "nbody":
            n, steps = case.inputs["count"]["u64"], case.inputs["iterations"]["u64"]
            row["interactions"] = n * n * steps
            row["nominal_gflops"] = (19 * n**2 + 12 * n) * steps / row["mean_seconds"] / 1e9
        if samples > 1:
            row["relative_standard_error"] = (
                statistics.stdev(times) / math.sqrt(samples) / row["mean_seconds"])
    return row


def run_cases(args, parser, paper, tmp):
    reference = None
    kernel = VARIANTS.get(args.kernel, args.kernel)
    if args.study_nbody and not args.cfal:
        parser.error("--study-nbody requires --cfal to generate and verify the full input")
    if args.scale or args.study_nbody:
        n, steps = args.scale or paper[args.study_nbody]
        if n < 1 or steps < 0 or kernel not in (None, "nbody"):
            parser.error("N-body probes require positive N and non-negative steps")
        if args.kernel == "nbody-symmetric" and n < 2:
            parser.error("the symmetric variant requires at least two bodies")
        if args.cfal:
            reference = compile_reference(args.cfal, "nbody", tmp)
            cases = [study_nbody(reference, n, steps)]
        else:
            cases = [nbody_case(f"{n}x{steps}", *initial_bodies(n), steps)]
    elif args.cfal:
        parser.error("--cfal requires --scale or --study-nbody")
    else:
        cases = [c for c in smoke_cases() if kernel in (None, c.kernel)]
    rows = []
    for case in cases:
        row = measure(args.driver, case, args.samples, args.resident, args.timeout,
                      args.kernel, reference)
        rows.append(row)
        print(row["program"], case.name, row["status"], row.get("error", row.get("median_seconds", "")),
              flush=True)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--driver", type=Path, required=True)
    parser.add_argument("--kernel", choices=(*KERNELS, *VARIANTS), help="defaults to the four main sources")
    parser.add_argument("--resident", action="store_true", help="one untimed resident turn")
    parser.add_argument("--samples", type=int, default=0, help="timed calls after validation warm-up")
    parser.add_argument("--timeout", type=int, default=120, help="per Mech subprocess in seconds")
    size = parser.add_mutually_exclusive_group()
    size.add_argument("--scale", nargs=2, type=int, metavar=("BODIES", "STEPS"),
                      help="one N-body probe, optionally with the CFAL reference")
    paper = {row["dataset"]: (int(row["n"]), int(row["steps"]))
             for row in datasets() if row["workload"] == "nbody"}
    size.add_argument("--study-nbody", choices=paper, help="100 billion interactions per call")
    parser.add_argument("--cfal", type=Path, help="CFAL-bench v2026-06-16 for N-body probes")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.samples < 0 or args.timeout < 1 or (args.resident and args.samples):
        parser.error("use a positive timeout, non-negative samples and no resident samples")
    args.driver = args.driver.resolve(strict=True)
    started = datetime.now(timezone.utc).isoformat()
    with tempfile.TemporaryDirectory() as tmp:
        rows = run_cases(args, parser, paper, tmp)
    if args.output:
        report = dict(machine=platform.machine(), system=platform.platform(), started_utc=started,
                      reference="CFAL Futhark C" if args.cfal else "small controls",
                      driver_sha256=file_digest(args.driver), runs=rows)
        if args.cfal:
            report["reference_source_sha256"] = PROGRAMS["nbody"][1]
            report["futhark"] = subprocess.check_output(["futhark", "--version"], text=True).splitlines()[0]
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    return int(any(row["status"] != "passed" for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
