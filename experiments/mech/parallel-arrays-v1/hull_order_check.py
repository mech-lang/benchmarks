"""Compare PBBS with the framed source in both orders. Keep the earlier control fixed too."""

import argparse
import json
import os
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

from baseline_cpu import checked_time, hull_worker, metadata, run_c, save
from multigrid_order_check import vm_counters
from run import ROOT, file_digest

BASELINE = ROOT / "results/apple-m1-baselines/hull-mech.json"


def measure(args, worker, row, folder, kind):
    points = args.inputs / row["dataset"] / "points.bin"
    samples = args.samples
    if kind == "mech":
        with points.open("rb") as source:
            lines = subprocess.check_output(
                [worker, str(row["n"]), str(samples)], stdin=source, text=True,
                cwd=folder, timeout=1800,
            ).splitlines()
        calls = [line.split() for line in lines]
        if ([int(c[0]) for c in calls] != list(range(samples + 1))
                or any(int(c[2]) != row["optimized_count"] for c in calls)):
            raise ValueError("unexpected index counts")
        times = [checked_time(float(c[1])) for c in calls]
        info = dict(warmup=times[0], seconds=times[1:], peak_bytes=max(int(c[3]) for c in calls))
        outputs = [folder / f"mech-{i}.bin" for i in range(samples + 1)]
    else:
        stdout, _ = run_c(args, args.pbbs, [points, samples], 1, folder)
        info = dict(seconds=[checked_time(float(t)) for t in stdout.split()])
        outputs = [folder / f"vertices-{i}.bin" for i in range(samples)]
    if len(info["seconds"]) != samples or any(
        file_digest(path) != row["optimized_sha256"] for path in outputs
    ):
        raise ValueError("missing timing or wrong ordered vertex indices")
    return dict(program=kind, **info, ordered_sha256=row["optimized_sha256"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("mech", "work", "inputs", "pbbs"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--samples", type=int, default=2)
    variants = parser.add_mutually_exclusive_group()
    variants.add_argument("--packed", action="store_true", help="use u32 coordinates and candidate lists")
    variants.add_argument("--fused", action="store_true", help="use the combined stable filters and ordered maxima")
    args = parser.parse_args()
    args.kernel = "quickhull-packed" if args.packed else "quickhull-fused" if args.fused else "quickhull"
    for key in ("mech", "work", "inputs", "pbbs"):
        setattr(args, key, getattr(args, key).resolve())
    args.work.mkdir(parents=True, exist_ok=True)
    old = json.loads(BASELINE.read_text())
    data = metadata(args, 1)
    if args.samples < 1 or file_digest(args.pbbs) != old["executable_sha256"]:
        raise ValueError("expected the archived PBBS executable and positive sample count")
    for row in old["runs"]:
        if file_digest(args.inputs / row["dataset"] / "points.bin") != row["input_sha256"]:
            raise ValueError("different point input")
    tmp = args.work / args.kernel
    tmp.mkdir(exist_ok=True)
    template = ROOT / (args.kernel + ".mec" if args.fused or args.packed else "quickhull-framed.mec")
    worker, build = hull_worker(args, tmp, args.inputs / "circle/points.bin",
                                old["runs"][0]["n"], old["levels"], template=template.read_text(), packed=args.packed)
    data.update(template_sha256=file_digest(template), levels=old["levels"])
    host = (file_digest(ROOT / "m1/baselines/packed_hull_worker.rs") if args.packed
            else old["build"]["host_sha256"])
    if (build["host_sha256"] != host or (args.kernel == "quickhull"
            and build["source_sha256"] != old["build"]["source_sha256"])):
        raise ValueError("different Mech program or host")
    meta = json.loads((tmp / "entry.metadata.json").read_text())
    scans = Counter(s["kind"] for s in meta["indexed_scans"])
    data.update(build=build, scans=dict(scans), baseline_sha256=file_digest(BASELINE),
                executable_sha256=file_digest(args.pbbs))
    print("linked", build["object_sha256"], scans, flush=True)
    for row in old["runs"]:
        for order in (("pbbs", "mech"), ("mech", "pbbs")):
            calls = []
            for kind in order:
                with tempfile.TemporaryDirectory(dir=tmp) as folder:
                    before = vm_counters()
                    call = measure(args, worker, row, Path(folder), kind)
                    after = vm_counters()
                    call.update(page_size=os.sysconf("SC_PAGE_SIZE"),
                                vm_pages={k: after[k] - before[k] for k in before})
                print(row["dataset"], kind, call["seconds"], flush=True)
                calls.append(call)
            data["runs"].append(dict(dataset=row["dataset"], n=row["n"],
                                     input_sha256=row["input_sha256"], calls=calls))
            save(args, data)


if __name__ == "__main__":
    main()
