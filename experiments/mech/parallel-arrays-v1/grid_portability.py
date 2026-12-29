"""Run the unchanged typed V-cycle on one worker, a CPU team and Metal."""
import argparse
from collections import Counter
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

import baseline_cpu as cpu
from draft16_grids import compile_grid
from draft16_suite import archive, check
from multigrid_controls import controls
from multigrid_order_check import vm_counters
from run import ROOT, digest, file_digest

PRIOR = "apple-m1-grid-layout"
SOURCE = ROOT/"multigrid-typed.mec"
GPU = ROOT/"m1/gpu"
WORKER = ROOT/"m1/baselines/grid_portability.rs"
TARGETS = ("one", "team", "metal", "hand")
STUDY = {"A": (256, 4), "B": (256, 20), "C": (512, 20)}


def save(path, rows):
    path.write_text(json.dumps(rows, indent=2, allow_nan=False)+"\n")


def build(mech, work):
    """Compile each dynamic object twice, also via the decoded artifact."""
    check(subprocess.check_output(["git", "diff", "HEAD"], cwd=mech), b"", "Mech worktree")
    driver = mech/"target/release/examples/polybench_qualification"
    lib = mech/"hosts/gpu/src/array_aot/metal"
    report = dict(mech_revision=cpu.output(["git", "rev-parse", "HEAD"], cwd=mech),
                  driver_sha256=file_digest(driver), source_sha256=file_digest(SOURCE),
                  worker_source_sha256=file_digest(WORKER),
                  bridge_sha256=file_digest(lib/"MetalGrid.swift"),
                  arithmetic_sha256=file_digest(lib/"binary64.metal"),
                  control_sha256=file_digest(GPU/"MultiGrid.metal"),
                  control_host_sha256=file_digest(GPU/"MultiGrid.swift"), builds={})
    case = archive(PRIOR+"/multigrid")["runs"][0]
    check(report["source_sha256"], case["build"]["source_sha256"], "typed grid")
    for target in TARGETS[:-1]:
        folder = work/target
        metal = target == "metal"
        obj = compile_grid(mech, driver, folder, metal, SOURCE,
                           workers=4 if target == "team" else 1, transfers=metal, worker=WORKER)
        grids = obj.pop("grids")
        if not grids:
            raise ValueError("no periodic traversals")
        meta = json.loads((folder/"emit-compact.metadata.json").read_text())
        obj.update(worker_sha256=file_digest(folder/"worker"),
                   periodic_sites=len(grids),
                   selected_sites=sum(bool(g.get("selected")) for g in grids),
                   expanded_sites=sum(s["kind"] == "expanded-grid" for s in meta["indexed_scans"]))
        if metal:
            obj["dylib_sha256"] = file_digest(folder/"libgrid.dylib")
            if not any(g.get("selected", {}).get("metal") for g in grids):
                raise ValueError("no Metal restriction")
        if target == "one":
            check(obj["object_sha256"], case["build"]["object_sha256"], "archived serial object")
        report["builds"][target] = obj
        print(target, obj["object_sha256"], file=sys.stderr, flush=True)
    shader = work/"hand.metal"
    shader.write_bytes((lib/"binary64.metal").read_bytes()+(GPU/"MultiGrid.metal").read_bytes())
    subprocess.run(["swiftc", "-O", "-parse-as-library", GPU/"MultiGrid.swift",
                    "-o", work/"hand"], check=True)
    report["builds"]["hand"] = dict(shader_sha256=file_digest(shader), worker_sha256=file_digest(work/"hand"))
    return report


def metal_events(log, n, steps):
    setup, measured = log.split("metal-ready\n")
    names = [s.removeprefix("metal-pipeline ") for s in setup.splitlines() if s.startswith("metal-pipeline ")]
    if not names or len(set(names)) != 1 or "metal-pipeline " in measured:
        raise ValueError("unexpected Metal compilation during timing")
    times, domains, elapsed = [], [], []
    for line in measured.splitlines():
        event, side, value = line.split()
        if event == "metal-grid":
            times.append(int(side))
            elapsed.append(cpu.checked_time(float(value)))
        elif event == "metal-domain":
            domains.append((int(side), int(value)))
        else:
            raise ValueError(line)
    check(times, [s for s, _ in domains], "one device timing per dispatch")
    check_dispatches(Counter(domains), n, steps)
    counts = {f"{side}/{tag}": count for (side, tag), count in sorted(Counter(domains).items())}
    return dict(device=names[0], prepared=len(names), gpu_seconds=math.fsum(elapsed), dispatches=counts)


def check_dispatches(events, n, steps):
    expected = Counter()
    for exponent in range(2, n.bit_length()):
        side = 1 << exponent
        expected[side, 3] = expected[side, 4] = steps
        expected[side, 2] = (2 + (side == n))*steps
    actual = Counter()
    for (side, tag), count in events.items():
        if type(count) is not int or count <= 0 or tag not in (2, 3, 4, 5):
            raise ValueError("invalid dispatch")
        actual[side, 2 if tag == 5 else tag] += count
    check(actual, expected, "full GPU level coverage")


def run_worker(work, target, n, steps, stream):
    args = [str(n), str(steps)]
    if target == "hand":
        cmd = [work/"hand", *args, work/"hand.metal"]
    else:
        cmd = [work/target/"worker", *args, "1"]
        if target == "metal":
            cmd.append("prepare")
    out = subprocess.run(cmd, stdin=stream, capture_output=True, text=True, check=True, timeout=1800)
    if target == "hand":
        result = json.loads(out.stdout)
        value = float(result.pop("residual"))
        check(result["submissions"], steps, "handwritten V-cycles")
    else:
        sample, seconds, residual, peak = out.stdout.split()
        check(sample, "1", "one full call")
        value = float(residual)
        result = dict(seconds=float(seconds), peak_bytes=int(peak))
        if target == "metal":
            result.update(metal_events(out.stderr, n, steps))
        elif target == "team" and n >= 64:
            tag, workers, batches = out.stderr.split()
            check([tag, workers], ["grid-team", "4"], "CPU team")
            if int(batches) < steps:
                raise ValueError("incomplete parallel traversals")
            result.update(workers=int(workers), batches=int(batches))
        else:
            check(out.stderr, "", "unexpected offload")
    cpu.checked_time(result["seconds"])
    result["result"] = value.hex()
    return result


def qualify(work):
    prior = archive(PRIOR+"/grid-controls")["runs"]
    rows = []
    with tempfile.TemporaryFile(dir=work) as stream:
        for n in (4, 8, 16, 32, 64, 128):
            for kind, data in controls(n):
                stream.seek(0)
                stream.write(data)
                stream.truncate()
                sha = digest(data)
                for steps in (1, 2, 4, 7):
                    ref = prior[len(rows)]
                    check([n, kind, steps, sha], [ref[k] for k in ("n","kind","cycles","input_sha256")],
                          "control input")
                    row = dict(n=n, kind=kind, steps=steps, input_sha256=sha, results={})
                    for target in TARGETS:
                        stream.seek(0)
                        call = run_worker(work, target, n, steps, stream)
                        check(call["result"], ref["checked"]["result"], f"{target} control {n} {kind} {steps}")
                        row["results"][target] = call["result"]
                    rows.append(row)
            print("matched", n, len(rows), flush=True)
    return rows


def run_nas(folder, nas, ref):
    text, _ = cpu.run_c(None, nas, [], 4, folder)
    if "VERIFICATION SUCCESSFUL" not in text:
        raise ValueError("NAS verification failed")
    workers, = [s for s in text.splitlines() if "Total threads" in s]
    check(int(workers.split()[-1]), 4, "OpenMP threads")
    result, = [s for s in text.splitlines() if "CFAL_TIME" in s]
    _, seconds, value = result.split()
    # Parallel NAS reductions can change low bits when the thread order changes.
    if not math.isclose(float(value), ref["reference"], rel_tol=1e-8, abs_tol=0):
        raise ValueError("NAS RMS differs from the reference")
    return dict(seconds=cpu.checked_time(float(seconds)), result=float(value).hex(),
                verified=True, workers=4)


def order(group, label, *, supplement=False):
    sequence = ["nas", "team"] if group == "cpu" else ["metal", "hand"]
    if label == "B":
        sequence.reverse()
    blocks = 2 if group == "cpu" and label != "C" else 1
    # Each block times both programs twice, once in each order. The
    # validation pass completes five blocks including the original timings.
    return (sequence + sequence[::-1]) * (5 - blocks if supplement else blocks)


def check_metal_files(work, builds):
    # These are loaded from disk at execution time, separately from each worker.
    check(file_digest(work/"hand.metal"), builds["hand"]["shader_sha256"], "handwritten shader")
    check(file_digest(work/"metal/libgrid.dylib"), builds["metal"]["dylib_sha256"], "Metal bridge")


def measure(args, builds, *, supplement=False, groups=("cpu", "gpu")):
    check_metal_files(args.work, builds)
    for group in groups:
        report = cpu.metadata(args, 4 if group == "cpu" else 0)
        report.update(kernel=group, page_bytes=os.sysconf("SC_PAGE_SIZE"),
                      source_sha256=file_digest(SOURCE))
        filename = ("extra-" if supplement else "") + group + ".json"
        for ref in archive(PRIOR+"/multigrid")["runs"]:
            label = ref["dataset"]
            n, steps = STUDY[label]
            nas = args.native/f"mg.{label}.x"
            check(file_digest(nas), ref["native_sha256"], "NAS executable")
            row = dict(dataset=label, n=n, steps=steps, input_sha256=ref["input_sha256"],
                       native_sha256=ref["native_sha256"], launches=[])
            with tempfile.TemporaryDirectory(dir=args.work) as tmp:
                folder = Path(tmp)
                rhs = folder/"rhs.bin"
                # Prepare identical input outside both programs' timed regions.
                run_nas(folder, nas, ref)
                check(file_digest(rhs), ref["input_sha256"], "NAS input")
                for side in order(group, label, supplement=supplement):
                    before = vm_counters()
                    start = time.perf_counter()
                    if side == "nas":
                        call = run_nas(folder, nas, ref)
                    else:
                        with rhs.open("rb") as stream:
                            call = run_worker(args.work, side, n, steps, stream)
                        check(call["result"], ref["residual"].hex(), f"{label} {side} residual")
                    wall = time.perf_counter()-start
                    after = vm_counters()
                    exe = {"nas":nas, "hand":args.work/"hand"}.get(side, args.work/side/"worker")
                    sha = file_digest(exe)
                    check(sha, ref["native_sha256"] if side == "nas" else builds[side]["worker_sha256"],
                          "timed executable")
                    check(file_digest(rhs), ref["input_sha256"], "full input")
                    call.update(side=side, executable_sha256=sha, process_seconds=wall,
                                vm_pages={k: after[k]-before[k] for k in before})
                    row["launches"].append(call)
                    print(group, label, side, call["seconds"], call["result"], call["vm_pages"]["Swapouts"],
                          flush=True)
            report["runs"].append(row)
            save(args.work/filename, report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("mech", "work", "native"):
        parser.add_argument("--"+key, required=True, type=lambda x: Path(x).resolve())
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--prepare-only", action="store_true")
    mode.add_argument("--measure-only", action="store_true")
    mode.add_argument("--complete-ten", action="store_true",
                      help="append the missing pairs to separate extra-cpu and extra-gpu files")
    mode.add_argument("--repeat-metal", action="store_true",
                      help="repeat just Metal ten times per side with a prepared build")
    args = parser.parse_args()
    args.kernel = "multigrid"
    args.work.mkdir(parents=True, exist_ok=True)
    if not (args.measure_only or args.complete_ten or args.repeat_metal):
        compiled = build(args.mech, args.work)
        save(args.work/"build.json", compiled)
        save(args.work/"controls.json", qualify(args.work))
    if not args.prepare_only:
        compiled = json.loads((args.work/"build.json").read_text())
        check(compiled["mech_revision"], cpu.output(["git","rev-parse","HEAD"],cwd=args.mech), "compiler")
        check(len(json.loads((args.work/"controls.json").read_text())), 48, "control count")
        if args.repeat_metal:
            from grid_portability_report import verify_build, verify_controls
            verify_build(compiled, archive(PRIOR+"/multigrid"))
            verify_controls(json.loads((args.work/"controls.json").read_text()))
            if any((args.work/name).exists() for name in ("gpu.json", "extra-gpu.json")):
                parser.error("Metal results already exist")
            for supplement in (False, True):
                measure(args, compiled["builds"], groups=("gpu",), supplement=supplement)
        else:
            if args.complete_ten:
                from grid_portability_report import load, summarize
                summarize(load(args.work))
                for group in ("cpu", "gpu"):
                    if (args.work/f"extra-{group}.json").exists():
                        parser.error("supplemental runs already exist")
            measure(args, compiled["builds"], supplement=args.complete_ten)
