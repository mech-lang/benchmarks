"""Compare original-source CPU and hybrid grid schedules to checked execution."""
import argparse
import collections
import json
import math
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import tempfile

import baseline_cpu as cpu
import grid
from multigrid_controls import controls
from run import ROOT, digest, file_digest

SOURCE = ROOT / "multigrid.mec"
COMPACT = ROOT / "multigrid-compact.mec"


def compile_grid(mech, driver, folder, metal, source=SOURCE, *, workers=1, transfers=False,
                 worker=ROOT / "m1/baselines/grid_worker.rs"):
    api = runpy.run_path(str(mech / "scripts/qualify-polybench-compact-call.py"))
    folder.mkdir()
    spec = folder / "inputs.json"
    spec.write_text(json.dumps(dict(B=dict(shape=[1, 512], values=[float(i*7 % 13)/16 for i in range(512)]),
                                    size=dict(u64=8), iterations=dict(u64=4))))
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MECH_", "LD_", "DYLD_"))}
    if workers != 1:
        if metal or not 2 <= workers <= 8:
            raise ValueError("select either Metal or a CPU team of 2 through 8 workers")
        env["MECH_COMPACT_GRID_WORKERS"] = str(workers)
    if metal:
        env["MECH_COMPACT_METAL_GRIDS"] = "transfers" if transfers else "1"
    records = []
    for mode in ("emit-compact", "emit-compact-decoded"):
        obj = folder / f"{mode}.o"
        reply = json.loads(subprocess.check_output([driver, source, spec, "0", f"{mode}={obj}"], env=env))
        if reply["status"] != "ok":
            raise ValueError(reply)
        meta = json.loads(Path(reply["metadata"]).read_text())
        grid.check_layout(meta)
        if file_digest(obj) != meta["object_sha256"]:
            raise ValueError("object hash mismatch")
        records.append(meta)
    meta = records[0]
    if records[1]["object_sha256"] != meta["object_sha256"]:
        raise ValueError("different original and decoded objects")
    graphs = [m["grid_fusion"] for m in meta.get("range_run_maps", []) if "grid_fusion" in m]
    if any(m["metal"] != metal for m in graphs):
        raise ValueError("inconsistent device choice")
    if workers > 1 and not any(g.get("worker_limit") == workers for g in graphs):
        raise ValueError("compiler did not emit CPU grid workers")
    shutil.copyfile(worker, folder / "main.rs")
    shutil.copytree(api["RUNTIME"], folder / "compact_runtime")
    obj = folder / "emit-compact.o"
    cmd = ["rustc", "--edition=2024", "-C", "opt-level=3", "-C", "panic=abort", "-C", f"link-arg={obj}"]
    if metal:
        bridge = mech / "hosts/gpu/src/array_aot/metal/MetalGrid.swift"
        lib = folder / "libgrid.dylib"
        flags = ["-O"] if transfers else []
        if transfers:
            cmd += ["--cfg", "grid_metal_storage"]
        subprocess.run(["swiftc", *flags, "-emit-library", bridge, "-o", lib], check=True)
        cmd += ["-C", f"link-arg={lib}"]
    subprocess.run(api["compact_runtime_link"](cmd+["main.rs", "-o", "worker"], obj), cwd=folder, check=True)
    return dict(driver_sha256=file_digest(driver), source_sha256=file_digest(source),
                object_sha256=meta["object_sha256"],
                decoded_identical=True, grids=graphs)


def measure(worker, n, cycles, data, metal):
    result = subprocess.run([worker, str(n), str(cycles), "1"], input=data, check=True,
                            capture_output=True, timeout=150)
    sample, elapsed, residual, peak = result.stdout.split()
    if sample != b"1" or not math.isfinite(float(residual)) or not float(elapsed) > 0:
        raise ValueError("invalid grid output")
    sizes = collections.Counter()
    for line in result.stderr.decode().splitlines():
        if line.startswith("metal-grid "):
            _, side, seconds = line.split()
            if not float(seconds) > 0 or not 4 <= int(side) <= n:
                raise ValueError("invalid GPU observation")
            sizes[side] += 1
    if bool(sizes) != metal or (metal and str(n) not in sizes):
        raise ValueError("missing or unexpected Metal execution")
    return dict(seconds=float(elapsed), result=float(residual).hex(), peak_bytes=int(peak),
                metal_dispatches=dict(sizes))


def compare(workers):
    for n in (4, 8, 16, 32, 64, 128):
        for kind, data in controls(n):
            for cycles in (1, 2, 4, 7):
                row = dict(n=n, kind=kind, cycles=cycles, input_sha256=digest(data))
                for key, worker in workers.items():
                    if key in ("earlier", "rewrite") and (n not in (32, 64, 128) or cycles != 4):
                        continue
                    call = measure(worker, n, cycles, data, key.endswith("hybrid"))
                    if key != "checked" and call["result"] != row["checked"]["result"]:
                        raise ValueError(f"changed FP64 residual {key} {n} {kind} {cycles}")
                    row[key] = call
                yield row


def nas_control(workers, nas, folder):
    ref = json.loads((ROOT / "results/apple-m1-full/grid-mech.json").read_text())
    target = next(row for row in ref["runs"] if row["dataset"] == "A")
    if file_digest(nas) != target["executable_sha256"]:
        raise ValueError("unexpected NAS executable")
    out, _ = cpu.run_c(None, nas, [], 1, folder)
    if "VERIFICATION SUCCESSFUL" not in out:
        raise ValueError("NAS validation failed")
    data = (folder / "rhs.bin").read_bytes()
    if digest(data) != target["input_sha256"]:
        raise ValueError("unexpected NAS grid")
    line, = [s for s in out.splitlines() if "CFAL_TIME" in s]
    residual = float(line.split()[2])
    if residual != target["optimized_residual"]:
        raise ValueError("different NAS residual")
    n, cycles = target["n"], target["steps"]
    record = dict(dataset="A", n=n, cycles=cycles, input_sha256=digest(data),
                  native_sha256=file_digest(nas), reference=residual)
    for key, worker in workers.items():
        call = measure(worker, n, cycles, data, key.endswith("hybrid"))
        if (call["result"] != record.get("checked", call)["result"] or
                not math.isclose(float.fromhex(call["result"]), residual, rel_tol=1e-8, abs_tol=0)):
            raise ValueError(f"changed Class A residual on {key}")
        record[key] = call
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mech", type=Path, required=True)
    parser.add_argument("--checked", type=Path, required=True, help="compact driver from 8edd9ab025")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--earlier", type=Path, help="compact driver from 5afae73946 before storage reuse")
    parser.add_argument("--nas", type=Path, help="instrumented NAS mg.A.x for the full Class A check")
    args = parser.parse_args()
    mech = args.mech.resolve()
    driver = mech / "target/release/examples/polybench_qualification"
    report = dict(source_sha256=file_digest(SOURCE), builds={}, runs=[])
    with tempfile.TemporaryDirectory() as tmp:
        workers = {}
        schedules = {"checked": (args.checked.resolve(), SOURCE), "fused": (driver, SOURCE),
                     "compact": (driver, COMPACT), "hybrid": (driver, SOURCE),
                     "compact_hybrid": (driver, COMPACT)}
        if args.earlier:
            schedules.update(earlier=(args.earlier.resolve(), SOURCE), rewrite=(args.earlier.resolve(), COMPACT))
        for key, (compiler, source) in schedules.items():
            folder = Path(tmp) / key
            build = compile_grid(mech, compiler, folder, key.endswith("hybrid"), source)
            print("compiled", key, build["object_sha256"][:10], flush=True)
            if bool(build["grids"]) != (key != "checked"):
                raise ValueError(f"unexpected graph selection {key}")
            if key == "fused" and not any(g["saved_vector_ops"] > 0 for g in build["grids"]):
                raise ValueError("no cross-plane reuse")
            if key not in ("checked", "earlier", "rewrite") and not any(0 < g["required_checks"] < g["checked_nodes"]
                                            for g in build["grids"]):
                raise ValueError("no proved check elimination")
            if key in ("fused", "compact") and not any(g.get("reuse") for g in build["grids"]):
                raise ValueError("no exclusive-use guards")
            report["builds"][key] = build
            workers[key] = folder / "worker"
        for row in compare(workers):
            report["runs"].append(row)
            if row["cycles"] == 4:
                print(row["n"], row["kind"], row["fused"]["peak_bytes"], row["compact"]["peak_bytes"], flush=True)
            args.output.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
        if args.nas:
            report["nas"] = nas_control(workers, args.nas.resolve(), Path(tmp))
            print("NAS A", {k: report["nas"][k]["peak_bytes"] for k in workers}, flush=True)
            args.output.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
    print("CPU", len(report["runs"]), "hybrid", sum("hybrid" in row for row in report["runs"]))


if __name__ == "__main__":
    main()
