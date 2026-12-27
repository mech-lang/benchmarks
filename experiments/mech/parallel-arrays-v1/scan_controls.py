"""Compare complete outputs with earlier Mech on small and adversarial inputs."""

import argparse
import json
import random
import struct
import subprocess
import tempfile
from pathlib import Path

import array_cpu
from run import ROOT, digest, file_digest


def points():
    for n in (1, 2, 3, 4, 7, 8, 9, 15, 16, 17, 65, 2501, 50000):
        rng = random.Random(n)
        for kind, pairs in (
            ("duplicates", [(1, 1)] * n),
            ("line", [(i, i * 2) for i in range(n)]),
            ("plateau", [(rng.randrange(7), rng.randrange(5)) for _ in range(n)]),
            ("wide", [(rng.randrange(1 << 31), rng.randrange(1 << 31)) for _ in range(n)]),
            ("curve", [(i, i * i) for i in range(n)]),
        ):
            yield kind, n, b"".join(struct.pack("<II", *xy) for xy in pairs)


def hull_cases(tmp, previous, current):
    for kind, n, buf in points():
        outputs = []
        for worker in (previous, current):
            with tempfile.TemporaryDirectory(dir=tmp) as path:
                subprocess.check_output([worker, str(n), "0"], cwd=path, input=buf, timeout=30)
                outputs.append((Path(path) / "mech-0.bin").read_bytes())
        if not outputs[0] or outputs[0] != outputs[1]:
            raise ValueError(f"changed indices for {n} {kind} points")
        yield dict(n=n, kind=kind, input_sha256=digest(buf), ordered_sha256=digest(outputs[0]))


def body_cases(n):
    rng = random.Random(n)
    xyz = [(rng.randrange(50) - 25) * .25 for _ in range(n * 3)]
    xyz[:6] = [0., -0., 0., 0., 0., 0.]
    unit = [1.] * n
    for kind, steps, column, rate, rows in (
        ("empty", 0, unit, .012, xyz),
        ("one", 1, unit, .012, xyz),
        ("several", 4, unit, .012, xyz),
        ("negative", 3, [-2.] * n, .012, xyz),
        ("fractional", 2, [.12345] * n, .012, xyz),
        ("unequal", 3, unit[:-1] + [2.], .012, xyz),
        ("late-guard", 3, unit, 1e35, xyz),
        ("large", 3, unit, .012, xyz[:-1] + [1e31]),
    ):
        if n > 1024 and kind not in ("one", "fractional"):
            continue
        yield kind, dict(P=dict(shape=[n, 3], values=rows), M=dict(shape=[n, 1], values=column),
                         delta=rate, count=dict(u64=n), iterations=dict(u64=steps))


def positions(driver, tmp, n, workers, cases):
    with tempfile.TemporaryDirectory(dir=tmp) as path:
        host, meta = array_cpu.build(driver, Path(path), ROOT / "nbody-openmp.mec",
                                     dict(P=[n, 3], M=[n, 1]), workers)
        layout = meta["layout"]
        cmd = [host, str(layout["output_bytes"]), str(layout["scratch_bytes"]), str(workers), "0"]
        for kind, inputs in cases:
            payload = array_cpu.frame(layout, inputs)
            data = subprocess.check_output(cmd, input=payload, timeout=30)[8:]
            if len(data) != n * 24:
                raise ValueError("incomplete position output")
            yield kind, digest(payload), data


def compare_bodies(tmp, previous, current):
    for n in (264, 1016, 1000, 4096, 512, 514):
        cases = list(body_cases(n))
        expected = list(positions(previous, tmp, n, 1, cases))
        for workers in (1, 2, 3, 4) if n == 264 else (4,):
            actual = positions(current, tmp, n, workers, cases)
            for ref, output in zip(expected, actual, strict=True):
                if ref != output:
                    raise ValueError(f"changed positions for {n} rows, {workers} workers, {ref[0]}")
                kind, sha, data = ref
                yield dict(n=n, workers=workers, kind=kind, input_sha256=sha, positions_sha256=digest(data))


def verify_pair_objects(driver, tmp):
    """Re-emit all three objects for each archived unit-weight configuration."""
    verified = []
    for archive in ("apple-m1-full/nbody-1c", "apple-m1-ordered-scans/nbody"):
        record = json.loads((ROOT / "results" / (archive + ".json")).read_text())
        workers = record["workers"]
        source = ROOT / "nbody-openmp.mec"
        if file_digest(source) != record["mech_source_sha256"]:
            raise ValueError("different source")
        for row in record["runs"]:
            n = row["n"]
            with tempfile.TemporaryDirectory(dir=tmp) as path:
                folder = Path(path)
                shapes = json.dumps(dict(P=[n, 3], M=[n, 1]))
                meta = json.loads(subprocess.check_output([driver, source, folder, "array", shapes, str(workers)]))
                hashes = {k: file_digest(folder / (k + ".o")) for k in meta["objects"]}
                if hashes != {k: v["object_sha256"] for k, v in row["objects"].items()}:
                    raise ValueError(f"different code for {n} rows and {workers} workers")
                verified.append(dict(n=n, workers=workers, hashes=hashes))
    return verified


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("old-hull", "hull", "old-driver", "driver", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--check-pairs", action="store_true", help="check all previously timed paired objects")
    args = parser.parse_args()
    hashes = {k: file_digest(path) for k, path in vars(args).items() if k not in ("output", "check_pairs")}
    with tempfile.TemporaryDirectory() as work:
        hulls = list(hull_cases(work, args.old_hull.resolve(), args.hull.resolve()))
        bodies = list(compare_bodies(work, args.old_driver.resolve(), args.driver.resolve()))
        record = dict(executables=hashes, quickhull=hulls, nbody=bodies)
        if args.check_pairs:
            record["paired_objects"] = verify_pair_objects(args.driver.resolve(), work)
        args.output.write_text(json.dumps(record, indent=2) + "\n")
        print(len(hulls), "hulls and", len(bodies), "position arrays matched byte for byte")
