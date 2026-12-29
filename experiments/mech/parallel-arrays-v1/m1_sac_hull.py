"""Time the 100-million point SaC program and verify returned coordinates against PBBS."""
import argparse
import array
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from baseline_cpu import checked_time, metadata, save
from hull_order_check import measure
from m1_additional import run_one
from m1_references import PBBS, compare_coordinates
from prepare_additional import hull, read
from qualify import generate_points, point_generator
from run import ROOT, digest, file_digest


def parse_output(points, indices, buf, log, *, check_corners=False):
    count, = re.findall(r"Found (\d+) elemens on the hull", log)
    seconds, = re.findall(r"^elapsed ([0-9.eE+-]+) s$", log, re.M)
    values = array.array("d", map(float, buf.split()))
    if len(values) != int(count) * 2:
        raise ValueError("missing output")
    return dict(seconds=checked_time(float(seconds)),
                **compare_coordinates(points, indices, values.tobytes(), check_corners=check_corners))


def run(args, tmp):
    data = metadata(args, 1)
    ref = json.loads(PBBS.read_text())
    if any(data[k] != ref[k] for k in ("cpu", "power", "system", "workers", "cfal")):
        raise ValueError("different host")
    src = hull(read(args.cfal, "quickhull/sac/src/quickhull.sac"), original=args.original)
    if src != args.source.read_text():
        raise ValueError("unexpected SaC adapter")
    # SaC's Fibre scanner requires a seekable stream.
    converter = tmp / "convert.c"
    converter.write_text(read(args.cfal, "quickhull/points2sac.c"))
    tool = tmp / "convert"
    subprocess.run(["cc", "-O2", converter, "-o", tool], check=True)
    generator = point_generator(args.cfal, tmp)
    data.update(source_sha256=file_digest(args.source), executable_sha256=file_digest(args.binary),
                converter_sha256=file_digest(converter))
    if args.recheck_with:
        archive = json.loads((ROOT / "results/apple-m1-ordered-scans/quickhull.json").read_text())
        worker = file_digest(args.recheck_with)
        if worker != archive["build"]["worker_sha256"]:
            raise ValueError("expected the Mech worker from the ordered comparison")
        data.update(worker_sha256=worker, worker_revision=archive["mech_revision"])
    for r in ref["runs"]:
        name = r["dataset"]
        if args.recheck_with and name not in ("circle", "rectangle"):
            continue
        if args.geometry and name != "quadratic":
            continue
        if args.original and name != "circle":
            continue
        if shutil.disk_usage(tmp).free < 7 * 2**30:
            raise RuntimeError("insufficient space to stage the PBBS and Fibre inputs")
        folder = tmp / name
        folder.mkdir()
        points = folder / "points.bin"
        generate_points(generator, name, r["n"], points)
        indices = (args.pbbs / name / "vertices-0.bin").read_bytes()
        if file_digest(points) != r["input_sha256"] or digest(indices) != r["optimized_sha256"]:
            raise ValueError("different input or hull")
        row = dict(dataset=name, n=r["n"], input_sha256=r["input_sha256"], calls=[])
        data["runs"].append(row)
        print("Running SaC", name, flush=True)
        fibre = tmp / "points.sac"
        subprocess.run([tool, points, fibre], check=True)
        # Repeat the two closest races with the original Mech worker between SaC calls.
        if args.recheck_with:
            row.update(mech_checks=[], order=["sac", "mech", "mech", "sac"])
        if args.geometry:
            row["order"] = ["sac", "sac"]
        for program in row.get("order", ["sac"]):
            if program == "mech":
                setup = argparse.Namespace(inputs=tmp, samples=1)
                info = measure(setup, args.recheck_with, r, folder, "mech")
                row["mech_checks"].append(info)
                print(name, "mech", info["seconds"], flush=True)
            else:
                with fibre.open("rb") as stream:
                    record, buf, log = run_one([args.binary], tmp, stream)
                if "error" not in record:
                    record.update(parse_output(points, indices, buf, log, check_corners=args.geometry))
                row["calls"].append(record)
                print(name, "sac", record.get("seconds"), record.get("count"),
                      record.get("matched"), record.get("error"), flush=True)
            save(args, data)
        fibre.unlink()
        points.unlink()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("mech", "cfal", "work", "binary", "source", "pbbs"):
        parser.add_argument("--" + key, required=True, type=lambda p: Path(p).resolve())
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--geometry", action="store_true", help="compare quadratic hulls after removing collinear intermediates")
    mode.add_argument("--original", action="store_true", help="run the uncorrected circle control")
    mode.add_argument("--recheck-with", type=lambda p: Path(p).resolve(), metavar="MECH_WORKER",
                      help="repeat circle and rectangle in both orders with the archived Mech worker")
    args = parser.parse_args()
    args.kernel = "sac-quickhull-original" if args.original else "sac-quickhull"
    if args.geometry:
        args.kernel += "-quadratic-recheck"
    if args.recheck_with:
        args.kernel += "-recheck"
    args.work.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        run(args, Path(folder))
