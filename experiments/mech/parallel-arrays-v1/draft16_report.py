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
from draft16_suite import WORK, archive, check
from run import ROOT, digest, file_digest

NAMES = {"nbody": ("N-body", "strict C"), "attention": ("Attention", "tiled C"),
         "quickhull": ("Quickhull", "PBBS C++"), "multigrid": ("MultiGrid", "NAS Fortran")}
SOURCES = {"nbody": "nbody-openmp.mec", "attention": "attention-f32.mec",
           "quickhull": "quickhull-packed.mec", "multigrid": "multigrid-compact.mec"}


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
    src = ROOT / SOURCES[key]
    if key == "quickhull":
        return framed_source(archive(WORK[key][1])["levels"], src.read_text()).encode()
    return src.read_bytes()


def label(key, case):
    if key == "attention":
        return f'{case["n"]}x{case["d"]}'
    return str(case["n"] if key == "nbody" else case["dataset"])


def validate(key, report, *, original=False, typed=False):
    reference = WORK[key][1]
    old = archive(reference)
    for field, expected in [("kernel", key), ("workers", 1), ("compiler_diff", digest(b"")),
                            ("reference", reference), ("cpu", "Apple M1"), ("cfal", old["cfal"])]:
        check(report[field], expected, field)
    check(len(report["runs"]), len(old["runs"]), "case count")
    program = file_digest(ROOT / "multigrid.mec") if original else digest(
        source(key, row=report["runs"][0] if typed else None))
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
            check(len(row[side]), 3 if key == "attention" else 1, "samples")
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


def read_suite(folder, earlier=None):
    # An explicit grid-only repeat keeps the original timing and revision
    # for every other program. Recompilation still covers all 13 inputs.
    reports = {}
    for key in WORK:
        directory = earlier if earlier is not None and key != "multigrid" else folder
        reports[key] = json.loads((directory / f"{key}.json").read_text())
    for key, report in reports.items():
        validate(key, report, typed=key == "multigrid" and any(
            row.get("source") == TYPED_GRID for row in report["runs"]))
        for field in ("system", "power", "cfal", "gcc"):
            check(report[field], reports["nbody"][field], field)
    prior = (earlier or folder) / "multigrid-original.json"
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
    p.add_argument("--earlier", type=Path, help="reuse the other three programs from this suite")
    args = p.parse_args()
    reports = read_suite(args.folder, args.earlier)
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
