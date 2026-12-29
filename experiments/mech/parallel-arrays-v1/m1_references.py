"""Time the CFAL Futhark programs on the large NAS and PBBS inputs on the M1."""
import argparse
import array
import json
import math
import mmap
import os
import shutil
import struct
import subprocess
import tempfile
import time
from pathlib import Path

from baseline_cpu import checked_time, metadata, output, save
from baseline_report import verify
from multigrid_order_check import vm_counters
from qualify import generate_points, point_generator
from run import ROOT, digest, file_digest
from upstream import PROGRAMS, compile_reference

PBBS = ROOT / "results/apple-m1-baselines/hull-mech.json"


def compare_hull(points, indices, data):
    """PBBS returns indices. Futhark returns clockwise pairs of doubles."""
    header = b"b\x02\x02 f64"
    count, columns = struct.unpack_from("<qq", data, len(header))
    coords = data[len(header) + 16:]
    if (not data.startswith(header) or columns != 2 or count <= 0 or
            len(coords) < count * 16 or coords[count * 16:] not in (b"", b"\n")):
        raise ValueError("invalid hull dimensions or binary output")
    return compare_coordinates(points, indices, coords[:count * 16])


def corners(coords):
    """Drop only points strictly between their neighbors on an integer segment."""
    points = []
    for x, y in struct.iter_unpack("<dd", coords):
        if not (x.is_integer() and y.is_integer() and 0 <= x < 2**32 and 0 <= y < 2**32):
            raise ValueError("expected unsigned integer coordinates")
        points.append((int(x), int(y)))
    result = bytearray()
    for i, (x, y) in enumerate(points):
        ax, ay = points[i - 1]
        bx, by = points[(i + 1) % len(points)]
        u, v = x - ax, y - ay
        w, z = bx - x, by - y
        cross = u * z - v * w
        if cross > 0 or (cross == 0 and u * w + v * z <= 0):
            raise ValueError("reversed turn, duplicate vertex or backtracking")
        if cross < 0:
            result += struct.pack("<II", x, y)
    if len(result) < 24:
        raise ValueError("expected at least three corners")
    return bytes(result)


def compare_coordinates(points, indices, coords, *, check_corners=False):
    """Compare ordered little-endian FP64 pairs to the vertices returned by PBBS."""
    if not coords or len(coords) % 16:
        raise ValueError("incomplete vertex sequence")
    count = len(coords) // 16
    expected = bytearray(4 * len(indices))
    with points.open("rb") as src, mmap.mmap(src.fileno(), 0, access=mmap.ACCESS_READ) as buf:
        for j, (i,) in enumerate(struct.iter_unpack("<I", indices)):
            struct.pack_into("<dd", expected, j * 16, *struct.unpack_from("<II", buf, i * 8))
    extra = {}
    if check_corners:
        observed, reference = corners(coords), corners(expected)
        extra.update(corners=len(observed) // 8, pbbs_corners=len(reference) // 8,
                     corners_sha256=digest(observed), pbbs_corners_sha256=digest(reference),
                     same_corners=observed == reference)
    return dict(count=count, pbbs_count=len(indices) // 4, pbbs_sha256=digest(indices),
                output_sha256=digest(coords), expected_sha256=digest(expected),
                matched=coords == expected, **extra)


def timed_call(exe, points, row, tmp):
    grid = exe.name == "multigrid"
    times = tmp / "timing"
    times.unlink(missing_ok=True)
    cmd = [exe, "-t", times, "-e", "mgNAS" if grid else "main"]
    if not grid:
        cmd.extend(["-b", "-r", "1"])  # one warmup like the PBBS and Mech calls
    n = row["n"]
    before = vm_counters()
    with (tmp / "result").open("wb") as sink, points.open("rb") as src:
        with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=sink) as proc:
            try:
                with proc.stdin as pipe:
                    if grid:
                        pipe.write(b"b\x02\x00 i64" + struct.pack("<q", row["steps"]))
                        pipe.write(b"\nb\x02\x03 f64" + struct.pack("<qqq", n, n, n))
                        shutil.copyfileobj(src, pipe, 1 << 20)
                    else:
                        pipe.write(b"b\x02\x02 f64" + struct.pack("<qq", n, 2))
                        for chunk in iter(lambda: src.read(1 << 20), b""):
                            pipe.write(array.array("d", array.array("I", chunk)).tobytes())
                deadline = time.monotonic() + 900
                while proc.poll() is None:
                    if time.monotonic() > deadline or shutil.disk_usage(tmp).free < 2 * 2**30:
                        raise RuntimeError("stopped to protect swap space or time limit")
                    time.sleep(1)
                if proc.returncode:
                    raise RuntimeError(f"Futhark status {proc.returncode}")
            finally:
                if proc.poll() is None:
                    proc.kill()
    after = vm_counters()
    micros, = times.read_text().split()
    timing = dict(seconds=checked_time(int(micros) / 1e6), warmups=int(not grid),
                  page_size=os.sysconf("SC_PAGE_SIZE"), vm_pages={k: after[k] - v for k, v in before.items()})
    return timing, (tmp / "result").read_bytes()


def run(args, tmp):
    report = metadata(args, 1)
    report.update(futhark=output(["futhark", "--version"]).splitlines()[0], backend="c")
    gen = point_generator(args.cfal, tmp)
    for kernel, source in [("multigrid", args.work / "grid-mech.json"), ("quickhull", PBBS)]:
        data = json.loads(source.read_text())
        if any(report[k] != data[k] for k in ("power", "cpu", "system", "workers", "cfal")):
            raise ValueError("different host or reference")
        exe = compile_reference(args.cfal, kernel, tmp)
        for row in data["runs"]:
            name = row["dataset"]
            verify("mg" if kernel == "multigrid" else kernel, data, row, "optimized")
            item = dict(kernel=kernel, dataset=name, n=row["n"], input_sha256=row["input_sha256"],
                        source_sha256=PROGRAMS[kernel][1], executable_sha256=file_digest(exe))
            if kernel == "multigrid":
                path = args.work / kernel / name / "rhs.bin"
                item["steps"] = row["steps"]
            else:
                path = tmp / "points.bin"
                generate_points(gen, name, row["n"], path)
                indices = (args.pbbs / name / "vertices-0.bin").read_bytes()
                if digest(indices) != row["optimized_sha256"]:
                    raise ValueError("PBBS reference changed")
            if file_digest(path) != row["input_sha256"]:
                raise ValueError("input changed")
            print("Running", name, flush=True)
            try:
                timing, buf = timed_call(exe, path, row, tmp)
                item.update(timing)
                if kernel == "multigrid":
                    residual = float(buf.decode().strip().removesuffix("f64"))
                    item.update(residual=residual, matched=math.isclose(
                        row["optimized_residual"], residual, rel_tol=1e-8))
                else:
                    item.update(compare_hull(path, indices, buf))
            except (RuntimeError, BrokenPipeError) as exc:
                item.update(error=str(exc), matched=False)
            print(name, item.get("seconds"), item["matched"], item.get("count"), item.get("error"), flush=True)
            report["runs"].append(item)
            save(args, report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for opt in ("mech", "cfal", "work", "pbbs"):
        parser.add_argument("--" + opt, required=True, type=lambda p: Path(p).resolve())
    parser.set_defaults(kernel="futhark")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        run(args, Path(folder))
