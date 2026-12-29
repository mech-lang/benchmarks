"""Untimed checks of code generation across names, shapes, values and operations."""

import argparse
import json
import math
from pathlib import Path
import random
import re
import struct
import subprocess
import tempfile

import array_cpu
from attention_order_check import SOURCE
from m1_gpu import TOLERANCE
from run import digest, file_digest


# Vary one feature at a time. None of these extents occurs in the timed study.
RECTANGLES = (
    ((96, 48, 160, 32), False, "stream"),
    ((97, 49, 163, 35), False, "elementary"),
    ((96, 48, 160, 32), True, "elementary"),
)


def renamed_source(alternate=False):
    # Change every user-defined identifier, including the function and row index.
    names = dict(Q="First", K="Second", V="Third", count="rows", larger="selecting",
                 attend="combine", queries="left", kt="right", values="last",
                 q="a", v="b", x="lhs", y="rhs", i="j", out="result",
                 scores="z", wide="converted", high="chosen", maximum="singleton",
                 peak="pivot", weights="factors")
    body = re.sub("--.*", "", SOURCE.read_text())
    text = re.sub(r"[A-Za-z][A-Za-z0-9]*", lambda m: names.get(m[0], m[0]), body)
    if alternate:
        return text.replace("lhs > rhs", "lhs < rhs").replace("math/exp", "math/sqrt")
    return text


def compare_emission(driver, folder, source, rows):
    original = source == SOURCE
    keys = "QKV" if original else ("First", "Second", "Third")
    for row in rows:
        dims = [row["n"], row["d"]]
        shapes = {key: dims for key in keys}
        for workers in (1, 4):
            record = row["cpu"][workers]
            meta = json.loads(subprocess.check_output(
                [driver, source, folder, "array", json.dumps(shapes), str(workers)]))
            objects = {obj: file_digest(folder / (obj + ".o")) for obj in meta["objects"]}
            if (objects != record["objects"]
                    or file_digest(folder / "runner.rs") != record["host_sha256"]
                    or original and meta["layout"] != record["layout"]):
                raise ValueError(f"changed CPU code or layout at {dims} on {workers} workers")
        plan = json.loads(subprocess.check_output(
            [driver, source, folder, "metal", json.dumps(shapes)]))
        if (digest(plan["schedule"]["source"].encode()) != row["metal"]["shader_sha256"]
                or plan["schedule"]["kernels"] != row["metal"]["plan"]["schedule"]["kernels"]
                or original and file_digest(folder / "plan.json") != row["metal"]["plan_sha256"]):
            raise ValueError(f"changed Metal code or dispatch at {dims}")


def rectangular(driver, metal_host, folder, source, dims, alternate, schedule):
    source.write_text(renamed_source(alternate))
    m, k, n, d = dims
    shapes = {"First": [m, k], "Second": [n, k], "Third": [n, d]}
    rng = random.Random(851)
    # All inputs are exact binary fractions, including after JSON conversion.
    matrices = {key: [[rng.randrange(-32, 33) / 128 for _ in range(cols)] for _ in range(rows)]
                for key, (rows, cols) in shapes.items()}
    flat = {key: [x for row in rows for x in row] for key, rows in matrices.items()}
    expected = []
    for left in matrices["First"]:
        z = [math.sumprod(left, right) for right in matrices["Second"]]
        if alternate:
            shift = min(z)
            w = [math.sqrt(x - shift) for x in z]
        else:
            shift = max(z)
            w = [math.exp(x - shift) for x in z]
        total = math.fsum(w)
        expected.extend(math.sumprod(w, col) / total for col in zip(*matrices["Third"]))

    def check(buf):
        got = struct.unpack(f"<{m*d}f", buf)
        error = max(abs(x-y) for x, y in zip(got, expected, strict=True))
        if not all(map(math.isfinite, got)) or error > TOLERANCE:
            raise ValueError("failed the direct FP64 reference")
        return error

    raw = {}
    for count in (1, 4):
        worker, meta = array_cpu.build(driver, folder, source, shapes, count)
        layout = meta["layout"]
        if layout["schedule"] != "row-products" or layout["output_shape"] != [m, d]:
            raise ValueError("unexpected CPU schedule or output shape")
        data = {k: dict(shape=shapes[k], values=v) for k, v in flat.items()}
        frame = array_cpu.frame(layout, dict(data, rows={"u64": m}))
        out = subprocess.check_output([worker, str(4*m*d), str(layout["scratch_bytes"]),
                                       str(count), "1"], input=frame, timeout=60)
        raw[count] = out[8:]
    if raw[1] != raw[4]:
        raise ValueError("CPU team size changed output bits")
    plan = json.loads(subprocess.check_output([driver, source, folder, "metal", json.dumps(shapes)]))
    kind = plan["schedule"]["kind"]
    if kind != schedule or plan["layout"]["output_shape"] != [m, d]:
        raise ValueError(f"unexpected Metal schedule {kind}")
    (folder / "inputs.json").write_text(json.dumps(flat))
    subprocess.run([metal_host, folder, str(m), str(m*d)], check=True, timeout=60)
    return dict(dimensions=dims, schedule=kind, source_sha256=file_digest(source),
                max_error_cpu=check(raw[1]), max_error_gpu=check((folder / "result.bin").read_bytes()))


def run(mech, work, gpu, compare_revision):
    driver = mech / "target/release/examples/fused_qualification"
    cpu = {w: json.loads((work / f"cpu-{w}.json").read_text()) for w in (1, 4)}
    metal = json.loads((gpu / "attention-full-uniform.json").read_text())
    sha = file_digest(driver)
    recorded = metal["driver_sha256"]
    if (not compare_revision and sha != recorded) or any(
            report["driver_sha256"] != recorded or report["source_sha256"] != file_digest(SOURCE)
            for report in (*cpu.values(), metal)):
        raise ValueError("use matching reports and the original source and compiler")
    rows = []
    for i, ref in enumerate(metal["runs"]):
        rows.append(dict(n=ref["n"], d=ref["d"], metal=ref,
                         cpu={w: doc["runs"][i] for w, doc in cpu.items()}))
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        compare_emission(driver, folder, SOURCE, rows)
        host = folder / "host"
        subprocess.run(["swiftc", "-O", mech / "hosts/gpu/src/array_aot/metal/MetalArray.swift",
                        mech / "scripts/metal-array-test/main.swift", "-o", host], check=True)
        source = folder / "unrelated.mec"
        source.write_text(renamed_source())
        compare_emission(driver, folder, source, rows)
        print("All renamed CPU objects, GPU shaders and dispatches match the measured builds.")
        cases = [rectangular(driver, host, folder, source, *case) for case in RECTANGLES]
        print("Rectangular controls passed on CPU and GPU.")
        result = dict(source_sha256=file_digest(SOURCE), driver_sha256=sha,
                      matched_shapes=[[r["n"], r["d"]] for r in rows],
                      rectangular=cases)
        if compare_revision:
            backend = "hosts/gpu/src/array_aot/metal/MetalArray.swift"
            old = subprocess.check_output(
                ["git", "show", cpu[1]["mech_revision"] + ":" + backend], cwd=mech)
            if old != (mech / backend).read_bytes() or sha != file_digest(driver):
                raise ValueError("changed Metal host or compiler during verification")
            result["measured_driver_sha256"] = recorded
            result["revision"] = subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=mech, text=True).strip()
            result["backend_sha256"] = digest(old)
            result["matched_reports"] = {
                f"cpu-{w}.json": file_digest(work / f"cpu-{w}.json") for w in (1, 4)
            }
            result["matched_reports"]["gpu"] = file_digest(gpu / "attention-full-uniform.json")
        path = compare_revision or work / "controls.json"
        path.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mech", required=True, type=Path)
    parser.add_argument("--work", required=True, type=Path)
    parser.add_argument("--gpu", type=Path, default=SOURCE.parent / "results/apple-m1-metal")
    parser.add_argument("--compare-revision", type=Path, metavar="REPORT",
                        help="Require the current compiler to reproduce the measured artifacts")
    args = parser.parse_args()
    run(args.mech.resolve(), args.work.resolve(), args.gpu, args.compare_revision)
