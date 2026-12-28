"""Compare one recursive Mech worker to the pinned SaC worker at full size."""
import argparse
import json
from pathlib import Path
import shutil
import statistics
import subprocess
import tempfile

import baseline_cpu as cpu
from draft16_suite import archive, check, hull_controls
from hull_order_check import measure
from m1_additional import PAGE, run_one
from m1_sac_hull import parse_output
from multigrid_order_check import vm_counters
from prepare_additional import read
from qualify import generate_points
from run import ROOT, digest, file_digest

SOURCE = ROOT / "quickhull-recursive-filters.mec"
PBBS = "apple-m1-baselines/hull-mech"
SAC = "apple-m1-full/sac-quickhull"
ORDERS = {"quadratic": ["sac", "mech", "mech", "sac"],
          "circle": ["sac", "mech", "mech", "sac"],
          "rectangle": ["mech", "sac", "sac", "mech"]}


def ratios(calls):
    sac = [cpu.checked_time(c["seconds"]) for c in calls if c["program"] == "sac"]
    mech = [c for c in calls if c["program"] == "mech"]
    check((len(sac), len(mech)), (2, 2), "launch count")
    first = [cpu.checked_time(c["first"]) for c in mech]
    repeat = [cpu.checked_time(c["repeat"]) for c in mech]
    return dict(first=statistics.mean(sac) / statistics.mean(first),
                repeat=statistics.mean(sac) / statistics.mean(repeat),
                pairs=[s / m for s, m in zip(sac, first, strict=True)])


def build(args, tmp, data):
    # Only the element type and column count are static. Reuse one compiled
    # object for every correctness control and every full input.
    sample = tmp / "sample.bin"
    sample.write_bytes(bytes(32))
    config = dict(P=dict(file=str(sample), packed_le="u32", shape=[4, 2]), count=dict(u64=4))
    worker, info = cpu.link_worker(args, tmp, "packed_hull_worker.rs", SOURCE, config,
                                   lambda m: cpu.check_hull_layout(m, packed=True))
    meta = json.loads((tmp / "entry.metadata.json").read_text())
    data.update(source=SOURCE.name, build=info, controls=hull_controls(worker, tmp),
                indexed_scans=meta["indexed_scans"], recursive_frames=meta["recursive_frames"],
                stack_bytes=meta["stack_bytes"])
    return worker


def compare(args, tmp, tool, worker, ref, expected, data):
    name, n = ref["dataset"], ref["n"]
    print("Staging", name, flush=True)
    folder = tmp / name
    folder.mkdir()
    points, fibre = folder / "points.bin", folder / "points.sac"
    generate_points(args.native / "gen_points", name, n, points)
    check(file_digest(points), ref["input_sha256"], "point cloud")
    indices = (args.native / name / "vertices-0.bin").read_bytes()
    check(digest(indices), ref["optimized_sha256"], "ordered PBBS output")
    subprocess.run([tool, points, fibre], check=True)
    if shutil.disk_usage(folder).free < 4 * 2**30:
        raise RuntimeError("less than 4 GiB free after staging inputs")
    record = dict(dataset=name, n=n, input_sha256=ref["input_sha256"],
                  fibre_sha256=file_digest(fibre), count=ref["optimized_count"], launches=[])
    data["runs"].append(record)
    setup = argparse.Namespace(inputs=tmp, samples=1)
    for program in ORDERS[name]:
        print(name, program, flush=True)
        with tempfile.TemporaryDirectory(dir=folder) as path:
            cwd = Path(path)
            if program == "mech":
                before = vm_counters()
                call = measure(setup, worker, ref, cwd, program)
                after = vm_counters()
                # SaC times one invocation after loading its input. Pair it
                # with the first invocation, never the faster of the two.
                call.update(first=call.pop("warmup"), repeat=call.pop("seconds")[0],
                            vm_pages={k: after[k]-before[k] for k in before}, page_size=PAGE)
            else:
                with fibre.open("rb") as stream:
                    call, buf, log = run_one([args.sac / "hull"], cwd, stream)
                if "error" in call:
                    raise RuntimeError(call["error"])
                call.update(program=program, **parse_output(points, indices, buf, log,
                                                           check_corners=name == "quadratic"))
                check(call["output_sha256"], expected["output_sha256"], "SaC output")
                check(call["same_corners" if name == "quadratic" else "matched"], True, name)
        record["launches"].append(call)
        cpu.save(args, data)
    record["sac_over_mech"] = ratios(record["launches"])
    print(name, record["sac_over_mech"], flush=True)
    cpu.save(args, data)


def run(args, tmp):
    status = subprocess.check_output(["git", "status", "--porcelain"], cwd=args.mech)
    check(status, b"", "Mech working tree")
    data = cpu.metadata(args, 1)
    ref, sac = archive(PBBS), archive(SAC)
    for k in ("cpu", "power", "system", "workers", "cfal"):
        check(data[k], ref[k], k)
        check(data[k], sac[k], k)
    tool, source = tmp / "convert", tmp / "convert.c"
    source.write_text(read(args.cfal, "quickhull/points2sac.c"))
    data["sac"] = dict(converter_sha256=file_digest(source),
                       executable_sha256=file_digest(args.sac / "hull"),
                       source_sha256=file_digest(args.sac / "hull.sac"))
    for k, value in data["sac"].items():
        check(value, sac[k], k)
    subprocess.run(["cc", "-O2", source, "-o", tool], check=True)
    worker = build(args, tmp, data)
    clouds = {r["dataset"]: r for r in ref["runs"]}
    expected = {r["dataset"]: r["calls"][0] for r in sac["runs"]}
    for name in ORDERS:
        with tempfile.TemporaryDirectory(dir=tmp) as path:
            compare(args, Path(path), tool, worker, clouds[name], expected[name], data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("cfal", "mech", "sac", "native", "work"):
        parser.add_argument("--" + key, type=lambda p: Path(p).resolve(), required=True)
    args = parser.parse_args()
    args.kernel = "paired"
    args.work.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.work) as directory:
        run(args, Path(directory))
