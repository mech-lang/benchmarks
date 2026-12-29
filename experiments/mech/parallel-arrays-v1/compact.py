"""Check and time the same compact Cranelift objects used for PolyBench qualification."""
import argparse
import json
import os
import platform
import runpy
import shutil
import statistics
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from cases import smoke_cases
from qualify import POINTS, point_generator
from local import mg, hull, attention, relative_error, score
from run import ROOT, digest, file_digest
from upstream import PROGRAMS, compile_reference, nbody_result, study_nbody


def emit(driver, source, path, obj, decoded):
    mode = "emit-compact-decoded" if decoded else "emit-compact"
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MECH_", "LD_", "DYLD_"))}
    output = subprocess.check_output([driver, source, path, "0", f"{mode}={obj}"],
                                     stderr=subprocess.PIPE, text=True, env=env, timeout=120)
    result = json.loads(output)
    if result["status"] != "ok":
        raise ValueError(result["error"])
    meta = json.loads(Path(result["metadata"]).read_text())
    if (meta["symbol"] != "mech_compact_closed_v2" or not meta["concrete_heap_context"]
            or file_digest(obj) != meta["object_sha256"]):
        raise ValueError("unexpected compact ABI or object")
    return meta


def compact(api, driver, program, case, samples, folder):
    source = ROOT / (program + ".mec")
    folder.mkdir()
    spec = folder / "inputs.json"
    data = json.dumps(case.inputs, sort_keys=True, allow_nan=False).encode()
    spec.write_bytes(data)
    obj = folder / "entry.o"
    meta = emit(driver, source, spec, obj, False)
    decoded = emit(driver, source, spec, folder / "decoded.o", True)
    if meta["object_sha256"] != decoded["object_sha256"]:
        raise ValueError("decoded source artifact emitted different code")
    if case.kernel == "nbody":
        shapes = [case.inputs["P"]["shape"]]
    elif case.kernel == "multigrid":
        shapes = []
    elif case.kernel == "quickhull":
        shapes = [[1, len(case.expected)]]
    else:
        shapes = [case.inputs["Q"]["shape"]]
    packets = api["packets"](vars(case), meta, shapes)
    if api["packets"](vars(case), decoded, shapes) != packets:
        raise ValueError("decoded source artifact emitted different input ABI")
    (folder / "packets.rs").write_text(packets)
    shutil.copyfile(api["WORKER"], folder / "main.rs")
    shutil.copytree(api["RUNTIME"], folder / "compact_runtime")
    command = ["rustc", "--edition=2024", "-C", "opt-level=3", "-C", "panic=abort",
               "-C", "link-arg=entry.o", "main.rs", "-o", "worker"]
    subprocess.run(api["compact_runtime_link"](command, obj), cwd=folder, check=True)
    times = []
    output_hash = None
    for _ in range(samples):
        stdout = subprocess.check_output([folder / "worker", "sample-warm"], text=True, timeout=120)
        calls = api["validation"](stdout, len(case.expected), True)
        for call in calls.values():
            if call["shapes"] != shapes or (output_hash and call["liveout_sha256"] != output_hash):
                raise ValueError("unstable compact result or shape")
            output_hash = call["liveout_sha256"]
            if call["max_absolute_error"] > 1e-12:
                raise ValueError("compact result exceeds FP64 tolerance")
        times.append(calls["actual"]["seconds"])
    return dict(program=program, kernel=case.kernel, case=case.name, status="passed",
                mode="compact-warm", source_sha256=file_digest(source), input_sha256=digest(data),
                object_sha256=meta["object_sha256"], worker_sha256=file_digest(folder / "worker"),
                output_bits_sha256=output_hash, cells=len(case.expected), shapes=shapes,
                decoded_identical=True, max_abs_error=calls["actual"]["max_absolute_error"],
                storage=calls["actual"]["storage"], numeric_phases=meta["numeric_phases"],
                cleanup=meta["cleanup"], samples_seconds=times, mean_seconds=statistics.mean(times),
                relative_standard_error=relative_error(times), median_seconds=statistics.median(times))


def fp64_attention(tree, tmp):
    # A separate same-width control for the FP64 online algorithm.
    path, sha = PROGRAMS["attention"]
    src = tree / path
    if file_digest(src) != sha:
        raise ValueError("unexpected CFAL reference")
    wide = tmp / "wide.fut"
    wide.write_text(src.read_text().replace("f32", "f64"))
    exe = tmp / "wide"
    subprocess.run(["futhark", "c", wide, "-o", exe], check=True)
    return exe, file_digest(wide)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--driver", type=Path, required=True)
    parser.add_argument("--cfal", type=Path, required=True)
    parser.add_argument("--mech", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--samples", type=int, default=15)
    parser.add_argument("--nbody", nargs=2, type=int, default=(1000, 3))
    parser.add_argument("programs", nargs="*")
    args = parser.parse_args()
    if args.samples < 2 or not __debug__:
        parser.error("need at least two samples and Python assertions enabled")
    report = dict(started_utc=datetime.now(timezone.utc).isoformat(), system=platform.platform(),
                  driver_sha256=file_digest(args.driver), checks=[], runs=[])
    api = runpy.run_path(str(args.mech.resolve() / "scripts/qualify-polybench-compact-call.py"))
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        for program in args.programs or ("multigrid-periodic", "quickhull-partition"):
            if program in ("multigrid-periodic", "quickhull-partition", "quickhull-recursive"):
                for case in smoke_cases():
                    if case.kernel == program.split("-")[0]:
                        row = compact(api, args.driver, program, case, 2, tmp / ("check-"+program+case.name))
                        report["checks"].append(row)
                        print("checked", program, case.name, flush=True)
            if program.startswith("nbody"):
                exe = compile_reference(args.cfal, "nbody", tmp)
                case = study_nbody(exe, *args.nbody)
                case.expected, times = nbody_result(exe, case.inputs, args.samples)
                cases = [(case, times)]
            elif program in ("multigrid", "multigrid-periodic"):
                cases = [mg(compile_reference(args.cfal, "multigrid", tmp), args.samples)]
            elif program == "attention-scalar-exp":
                exe, wide_hash = fp64_attention(args.cfal, tmp)
                case, times = attention(exe, args.samples)
                case.inputs["width"] = {"u64": case.inputs["Q"]["shape"][1]}
                cases = [(case, times)]
            elif program in ("quickhull-compact", "quickhull-partition", "quickhull-recursive"):
                exe = compile_reference(args.cfal, "quickhull", tmp)
                generator = point_generator(args.cfal, tmp)
                cases = [hull(exe, args.samples, generator, name) for name in POINTS]
            else:
                parser.error(f"unsupported program {program}")
            for case, times in cases:
                row = compact(api, args.driver, program, case, args.samples, tmp / ("build-"+program+case.name))
                row["reference"] = "CFAL Futhark C"
                row["futhark_source_sha256"] = PROGRAMS[case.kernel][1]
                if case.kernel == "attention":
                    row["reference"] += " with f32 replaced by f64"
                    row["futhark_source_sha256"] = wide_hash
                score(row, times)
                report["runs"].append(row)
                print(program, case.name, row["mean_seconds"], row["futhark_relative_to_mech"], flush=True)
                args.output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
