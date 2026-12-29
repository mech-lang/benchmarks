"""Run the complete CFAL input grid once, recording admission and failure evidence."""
import argparse
import hashlib
import json
import math
import platform
import struct
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from portability import datasets
from run import ROOT, digest, file_digest, invoke
from upstream import compile_reference, study_nbody

SOURCES = {"nbody": "nbody", "mg": "multigrid", "attention": "attention-f32",
           "quickhull": "quickhull"}
POINTS = {
    "circle": "e4185cff887d25495545289e43fc9e54",
    "rectangle": "65ae492980ff84b4cf799d69c7d5ba7f",
    "quadratic": "c46ca91e05ec7c3ccfcfe632c0a24475",
}


def point_generator(tree, tmp):
    src = tree / "quickhull/gen_points.c"
    if file_digest(src) != "895cfdf8623ea04bc4053a2d8ab0de0e01fa5365cee66b155614985ce3eb3b3b":
        raise ValueError("unexpected CFAL point generator")
    if sys.byteorder != "little":
        raise ValueError("gen_points.c expects little-endian native ints here")
    exe = tmp / "gen_points"
    subprocess.run(["cc", "-O2", "-ffp-contract=off", "-Drand=cfal_rand", "-Dsrand=cfal_srand",
                    src, ROOT / "points_rng.c", "-o", exe], check=True)
    return exe


def generate_points(exe, dataset, n, out):
    with out.open("wb") as f:
        subprocess.run([exe, "2000000000", "2000000000", str(n), dataset[0]], stdout=f, check=True)
    if out.stat().st_size != 8 * n:
        raise ValueError("wrong point count")
    if n == 100_000_000:
        checksum = hashlib.md5(usedforsecurity=False)
        with out.open("rb") as f:
            for part in iter(lambda: f.read(1 << 20), b""):
                checksum.update(part)
        actual = checksum.hexdigest()
        if actual != POINTS[dataset]:
            raise ValueError(f"{dataset} differs from the archive's input/MD5SUMS ({actual})")


def unpack(stream, out, kind, axes, shape):
    header = b"b\x02" + bytes([len(axes)]) + b" " + kind.encode() + struct.pack(
        "<" + "q" * len(axes), *axes)
    if stream.read(len(header)) != header or math.prod(axes) != math.prod(shape):
        raise ValueError("wrong input type or dimensions in Futhark binary data")
    left = math.prod(axes) * {"f32": 4, "f64": 8}[kind]
    with out.open("wb") as f:
        while left:
            block = stream.read(min(left, 1 << 20))
            if not block:
                raise ValueError("truncated Futhark array")
            f.write(block)
            left -= len(block)
    if stream.read(1) != b"\n":
        raise ValueError("missing Futhark binary result delimiter")
    return dict(file=str(out), packed_le=kind, shape=shape)


def inputs(row, exe, tmp):
    kernel, n = row["workload"], int(row["n"])
    if kernel == "nbody":
        return study_nbody(exe, n, int(row["steps"])).inputs
    if kernel == "quickhull":
        out = tmp / "P"
        generate_points(exe, row["dataset"], n, out)
        return dict(P=dict(file=str(out), packed_le="u32", shape=[n, 2]), count={"u64": n})
    d = int(row["d"]) if kernel == "attention" else None
    args = str(n) if kernel == "mg" else f"{n // d} {d}"
    with subprocess.Popen([exe, "-e", "mk_input", "-b"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as child:
        child.stdin.write(args.encode() + b"\n")
        child.stdin.close()
        try:
            if kernel == "mg":
                data = dict(B=unpack(child.stdout, tmp / "B", "f64", [n]*3, [1, n**3]),
                            size={"u64": n}, iterations={"u64": int(row["steps"])})
            else:
                data = {key: unpack(child.stdout, tmp / key, "f32", axes, [n, d])
                        for key, axes in (("Q", [n//d, d, d]), ("K", [n, d]), ("V", [n, d]))}
                data["count"] = {"u64": n}
            if child.stdout.read(1) or child.wait():
                raise ValueError("unexpected mk_input output or failure")
        finally:
            child.stdout.close()
    return data


def fingerprint(data):
    # Stable across temporary directory names, covers every input byte.
    specs = {k: {**v, "file": file_digest(Path(v["file"]))}
             if isinstance(v, dict) and "file" in v else v for k, v in data.items()}
    return digest(json.dumps(specs, sort_keys=True, allow_nan=False).encode())


def check_uniform_attention(data, result):
    n, d = data["Q"]["shape"]
    # The archived generator returns all ones. N is a power of two. Each
    # normalized weight is exactly 1/N, so every output must be exactly one.
    ones = struct.pack("<f", 1) * (n * d)
    if n < 1 or n & (n - 1) or any(
            data[k]["shape"] != [n, d] or data[k]["packed_le"] != "f32"
            or Path(data[k]["file"]).read_bytes() != ones for k in ("Q", "K", "V")):
        raise ValueError("expected the archived uniform FP32 attention input")
    if (result.get("mode") != "verified-warm" or result.get("element") != "f32"
            or result.get("shape") != [n, d] or len(result["values"]) != n*d
            or any(type(x) is not float or x != 1.0 for x in result["values"])):
        raise ValueError("incorrect uniform attention result")


def probe(driver, source, data, mode, timeout, tmp):
    path = tmp / "inputs.json"
    path.write_text(json.dumps(data, allow_nan=False))
    try:
        result, rss = invoke([driver, source, path, "0", mode], timeout, tmp)
    except subprocess.TimeoutExpired:
        return dict(status="timeout", seconds=timeout)
    except ValueError as error:
        return dict(status="driver-error", error=str(error)[:500])
    if result["status"] != "ok":
        return dict(status="rejected", error=result["error"][:1000], peak_rss_bytes=rss)
    if mode == "compute-check":
        return dict(status="lowered", peak_rss_bytes=rss)
    if source.stem == "attention-f32":
        try:
            check_uniform_attention(data, result)
        except ValueError as error:
            return dict(status="wrong-result", error=str(error), peak_rss_bytes=rss)
        return dict(status="validated", peak_rss_bytes=rss, cells=len(result["values"]),
                    work=result["work"], output_sha256=digest(json.dumps(result["values"]).encode()))
    # One untimed invocation cannot qualify a speed ratio.
    return dict(status="completed-unverified", peak_rss_bytes=rss,
                output_sha256=digest(json.dumps(result["values"], allow_nan=False).encode()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cfal", required=True, type=Path)
    parser.add_argument("--driver", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("workloads", nargs="*")
    args = parser.parse_args()
    report = dict(started_utc=datetime.now(timezone.utc).isoformat(), system=platform.platform(),
                  driver_sha256=file_digest(args.driver), timeout_seconds=args.timeout,
                  sources={}, cases=[])
    for kernel in args.workloads or SOURCES:
        program = SOURCES[kernel]
        source = ROOT / (program + ".mec")
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            gpu = probe(args.driver, source, {}, "compute-check", args.timeout, tmp)
            report["sources"][kernel] = dict(program=program, sha256=file_digest(source), gpu=gpu)
            print(kernel, "GPU", gpu["status"], gpu.get("error", "")[:105], flush=True)
            exe = (point_generator(args.cfal, tmp) if kernel == "quickhull" else
                   compile_reference(args.cfal, {"mg": "multigrid"}.get(kernel, kernel), tmp))
            for row in datasets(True):
                if row["workload"] != kernel:
                    continue
                data = inputs(row, exe, tmp)
                cell = dict(workload=kernel, dataset=row["dataset"], input_sha256=fingerprint(data),
                            native=probe(args.driver, source, data, "verified-warm", args.timeout, tmp))
                report["cases"].append(cell)
                print(kernel, row["dataset"], cell["native"]["status"],
                      cell["native"].get("error", "")[:140], flush=True)
                args.output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
