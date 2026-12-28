"""Check the full single-worker matrix and print a table in multiples of Mech."""
import argparse
import csv
import json
import math
from pathlib import Path
import statistics
import subprocess
import tempfile

from baseline_cpu import framed_source
from compact import emit
from draft16_suite import RECURSIVE_HULL, WORK, archive, check
from run import ROOT, digest, file_digest

NAMES = {"nbody": ("N-body", "strict C"), "attention": ("Attention", "tiled C"),
         "quickhull": ("Quickhull", "PBBS C++"), "multigrid": ("MultiGrid", "NAS Fortran")}
SOURCES = {"nbody": "nbody-openmp.mec", "attention": "attention-f32.mec",
           "quickhull": RECURSIVE_HULL, "multigrid": "multigrid-compact.mec"}


TYPED_GRID = "multigrid-typed.mec"


def typed_grid(row):
    """Use the exact archived bytes for runs made before the record alias correction."""
    old = ROOT / "results/apple-m1-grid-phases" / TYPED_GRID
    return old if row["build"]["source_sha256"] == file_digest(old) else ROOT / TYPED_GRID


def record_control(program=ROOT / TYPED_GRID):
    """Change only the coefficient representation, keeping the old solver states."""
    typed = program.read_text()
    earlier = (ROOT / SOURCES["multigrid"]).read_text()
    # Keep the typed signature and input constants on either side of
    # the state declarations and transitions from the earlier program.
    start, end = "  | :Next(", "rhs :="
    states = earlier[earlier.index(start):earlier.index(end)]
    return (typed[:typed.index(start)] + states + typed[typed.index(end):]).encode()


def source(key, *, row=None):
    if key == "multigrid" and row and row.get("source") == TYPED_GRID:
        return typed_grid(row).read_bytes()
    if key == "quickhull" and row is not None and "source" not in row:
        # Only the original archive compiled generated traversal frames.
        legacy = (ROOT / "quickhull-packed.mec").read_text()
        return framed_source(archive(WORK[key][1])["levels"], legacy).encode()
    return (ROOT / SOURCES[key]).read_bytes()


def label(key, case):
    if key == "attention":
        return f'{case["n"]}x{case["d"]}'
    return str(case["n"] if key == "nbody" else case["dataset"])


def validate_recursive_hull(report):
    first = report["runs"][0]
    check(first["build"]["host_sha256"], file_digest(ROOT / "m1/baselines/packed_hull_worker.rs"),
          "packed worker")
    check(first["controls"], archive("apple-m1-ordered-scans/controls")["quickhull"],
          "small ordered hulls")
    for i, row in enumerate(report["runs"]):
        check(row["source"], RECURSIVE_HULL, "recursive hull source")
        check(row["build"]["driver_sha256"], report["driver_sha256"], "driver")
        for field in ("object_sha256", "host_sha256"):
            check(row["build"][field], first["build"][field], field)
        check(row["scans"], first["scans"], "root scans")
        if not row["scans"].get("lexicographic-extrema") or not row["scans"].get("indexed-batch"):
            raise ValueError("missing extrema or partition scan")
        check(row["recursive_frames"], first["recursive_frames"], "recursive bodies")
        check(row["stack_bytes"], first["stack_bytes"], "recursive stack bound")
        frames = row["recursive_frames"]
        if not frames or not 0 < row["stack_bytes"] <= 65536:
            raise ValueError("missing or oversized recursive frames")
        for frame in frames:
            check(frame["depth"], 24, "checked recursion limit")
            if (not 0 < frame["stack_bytes"] * frame["depth"] <= row["stack_bytes"]
                    or frame["code_bytes"] <= 0 or frame["entry"] == frame["exit"]):
                raise ValueError("invalid frame")
            if not any(scan["kind"] == "indexed-batch" for scan in frame["indexed_scans"]):
                raise ValueError("missing recursive scan")
        order = ["mech", "native"][::(-1)**i]
        check(row["order"], order + order[::-1], "paired launch order")
        samples = {"mech": [], "native": []}
        peaks = []
        for side, call in zip(row["order"], row["launches"], strict=True):
            check(call["program"], "pbbs" if side == "native" else side, "launch")
            check(call["ordered_sha256"], row["output_sha256"], "ordered vertices")
            check(len(call["seconds"]), 2, "timed calls per launch")
            samples[side].extend(call["seconds"])
            if side == "mech":
                if not math.isfinite(call["warmup"]) or call["warmup"] <= 0 or call["peak_bytes"] <= 0:
                    raise ValueError("invalid warmup or memory")
                peaks.append(call["peak_bytes"])
        check(row["peak_payload_bytes"], max(peaks), "peak live array bytes")
        for side, times in samples.items():
            check(row[side], times, "timed calls")


def validate(key, report, *, original=False, typed=False):
    reference = WORK[key][1]
    old = archive(reference)
    for field, expected in [("kernel", key), ("workers", 1), ("compiler_diff", digest(b"")),
                            ("reference", reference), ("cpu", "Apple M1"), ("cfal", old["cfal"])]:
        check(report[field], expected, field)
    check(len(report["runs"]), len(old["runs"]), "case count")
    recursive = key == "quickhull" and "source" in report["runs"][0]
    if recursive:
        validate_recursive_hull(report)
    samples = 4 if recursive else 3 if key == "attention" else 1
    program = file_digest(ROOT / "multigrid.mec") if original else digest(
        source(key, row=report["runs"][0] if typed or key == "quickhull" else None))
    for row, case in zip(report["runs"], old["runs"], strict=True):
        check(str(row["dataset"]), label(key, case), "input label")
        check(row["build"]["source_sha256"], program, "Mech program")
        if typed and key == "multigrid":
            check(row["source"], TYPED_GRID, "typed grid source")
        baseline = case["uniform"] if key == "attention" else case
        check(row["input_sha256"], baseline["input_sha256"], "input")
        if key == "attention":
            exe = old["native"]["executable_sha256"]
            check(row["output_sha256"], baseline["output_sha256"], "FP32 results")
            if not 0 <= row["max_abs_error"] <= 2e-6:
                raise ValueError("FP32 error")
        elif key == "nbody":
            exe = old["builds"]["strict"]["executable_sha256"]
            check(row["steps"], case["steps"], "step count")
            check(row["output_sha256"], case["strict_sha256"], "positions")
        elif key == "quickhull":
            exe = old["executable_sha256"]
            check(row["n"], case["n"], "point count")
            check(row["count"], case["optimized_count"], "vertex count")
            check(row["output_sha256"], case["optimized_sha256"], "ordered hull")
        else:
            exe = case["executable_sha256"]
            for field in ("n", "steps"):
                check(row[field], case[field], field)
            check(row["reference"], case["optimized_residual"], "NAS reference")
            if not math.isclose(row["residual"], row["reference"], rel_tol=1e-8, abs_tol=0):
                raise ValueError("NAS residual")
        check(row["native_sha256"], exe, "native executable")
        for side in ("native", "mech"):
            check(len(row[side]), samples, "samples")
            if not all(math.isfinite(v) and v > 0 for v in row[side]):
                raise ValueError("nonpositive or nonfinite timing")
        check(row["ratio"], statistics.mean(row["native"])/statistics.mean(row["mech"]), "ratio")


def recompile(mech, key, row):
    """Re-emit each object on the target revision without retiming the earlier run."""
    drivers = mech / "target/release/examples"
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        build = row["build"]
        if key in ("nbody", "attention"):
            shapes = {p["name"]: p["shape"] for p in build["layout"]["inputs"] if p["shape"]}
            driver = drivers / "fused_qualification"
            meta = json.loads(subprocess.check_output(
                [driver, ROOT / SOURCES[key], folder, "array", json.dumps(shapes), "1"]))
            check(meta["layout"], build["layout"], "ABI and schedule")
            check(file_digest(folder / "runner.rs"), build["host_sha256"], "runner")
            actual = {name: file_digest(folder / (name+".o")) for name in meta["objects"]}
            expected = {name: obj["object_sha256"] for name, obj in build["objects"].items()}
        else:
            # Compact programs have dynamic inputs. A small frame must emit
            # the exact same object as the archived full-size input.
            driver = drivers / "polybench_qualification"
            if key == "quickhull":
                points = folder / "input.bin"
                points.write_bytes(bytes(8*4))
                data = dict(P=dict(file=str(points), packed_le="u32", shape=[4, 2]), count=dict(u64=4))
            else:
                data = dict(B=dict(shape=[1, 64], values=[0.0]*64), size=dict(u64=4), iterations=dict(u64=1))
            config = folder / "inputs.json"
            config.write_text(json.dumps(data))
            src = folder / "program.mec"
            src.write_bytes(source(key, row=row))
            actual = {"entry": emit(driver, src, config, folder / "entry.o", False)["object_sha256"]}
            expected = {"entry": build["object_sha256"]}
        check(actual, expected, f'{key} {row["dataset"]} machine code')
        return dict(dataset=row["dataset"], driver_sha256=file_digest(driver), hashes=actual)


def read_suite(folder, *earlier):
    # Keep each program's actual timing revision. A newer run can replace
    # any complete program, never individual samples or selected datasets.
    def path(name):
        return next((f / name for f in (folder, *earlier) if (f / name).is_file()), folder / name)

    reports = {key: json.loads(path(f"{key}.json").read_text()) for key in WORK}
    for key, report in reports.items():
        validate(key, report, typed=key == "multigrid" and any(
            row.get("source") == TYPED_GRID for row in report["runs"]))
        for field in ("system", "power", "cfal", "gcc"):
            check(report[field], reports["nbody"][field], field)
    prior = path("multigrid-original.json")
    if prior.exists():
        old = json.loads(prior.read_text())
        validate("multigrid", old, original=True)
        for a, b in zip(old["runs"], reports["multigrid"]["runs"], strict=True):
            check(a["residual"].hex(), b["residual"].hex(), f'changed FP64 result on {a["dataset"]}')
            check(a["build"]["host_sha256"], b["build"]["host_sha256"], "grid worker")
    return reports


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--recompile", type=Path, help="Mech checkout with freshly built drivers")
    p.add_argument("--earlier", type=Path, action="append", default=[],
                   help="fallback suite for missing programs, repeat from newest to oldest")
    args = p.parse_args()
    reports = read_suite(args.folder, *args.earlier)
    if args.recompile:
        def git(*cmd):
            return subprocess.check_output(["git", *cmd], cwd=args.recompile)
        check(git("diff", "HEAD"), b"", "working tree")
        revision = git("rev-parse", "HEAD").decode().strip()
        runs = {}
        for key, report in reports.items():
            runs[key] = []
            compact = {}
            for row in report["runs"]:
                # One object serves all dynamic frames with the same hash.
                sha = row["build"].get("object_sha256")
                if sha and sha in compact:
                    record = dict(compact[sha], dataset=row["dataset"])
                else:
                    record = recompile(args.recompile.resolve(), key, row)
                    if sha:
                        compact[sha] = record
                runs[key].append(record)
        (args.folder / "objects.json").write_text(json.dumps(
            dict(mech_revision=revision, runs=runs), indent=2)+"\n")
    with (args.folder / "ratios.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["program", "input", "control", "mech", "native_over_mech", "timed_compiler"])
        print("| Program | Input | Control | Mech | Control time / Mech time |")
        print("|---|---|---|---:|---:|")
        for key, report in reports.items():
            name, control = NAMES[key]
            for row in report["runs"]:
                target = row["dataset"]
                ratio = row["ratio"]
                print(f"| {name} | {target} | {control} | 1.000× | {ratio:.3f}× |")
                writer.writerow([name, target, control, 1, ratio, report["mech_revision"]])


if __name__ == "__main__":
    main()
