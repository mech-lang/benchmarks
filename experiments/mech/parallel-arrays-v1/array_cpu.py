"""Compile one ordinary Mech source. Transport typed inputs using its emitted ABI."""
import json
import math
import platform
import struct
import subprocess
import time

from run import ROOT, file_digest

TYPES = {"u64": "Q", "f64": "d", "f32": "f"}


def build(driver, tmp, source, shapes, workers):
    start = time.perf_counter()
    meta = json.loads(subprocess.check_output(
        [driver, source, tmp, "array", json.dumps(shapes), str(workers)]))
    compiled = time.perf_counter()
    layout = meta["layout"]
    if meta["profile"] != "array" or layout["workers"] != workers or "array" not in meta["objects"]:
        raise ValueError("missing array entry")
    worker = tmp / "array_worker"
    args = ["rustc", "--edition=2024", "-C", "opt-level=3", tmp/"runner.rs", "-o", worker]
    for name in meta["objects"]:
        args += ["-C", f"link-arg={tmp / (name + '.o')}"]
    subprocess.run(args, check=True)
    linked = time.perf_counter()
    objects = {}
    for name in meta["objects"]:
        path = tmp / (name + ".o")
        item = dict(object_sha256=file_digest(path))
        if platform.system() == "Darwin" and platform.machine() == "arm64":
            asm = subprocess.check_output(["otool", "-tv", path], text=True)
            item["instructions"] = {op: asm.count(op) for op in
                                    ("fsqrt.2d", "fdiv.2d", "fmla.2d", "fmadd", "fmla.4s")}
        objects[name] = item
    return worker, dict(program=source.stem, source_sha256=file_digest(source),
                        worker_sha256=file_digest(worker), host_sha256=file_digest(tmp/"runner.rs"),
                        compile_seconds=compiled-start, link_seconds=linked-compiled,
                        layout=layout, objects=objects)


def frame(layout, data):
    buf = bytearray(layout["input_bytes"])
    for port in layout["inputs"]:
        name, kind, shape = port["name"], port["element"], port["shape"]
        x = data[name]
        if shape:
            if x["shape"] != shape:
                raise ValueError(f"wrong input shape for {name}")
            raw = x.get("bytes")
            if raw is None:
                raw = struct.pack(f"<{math.prod(shape)}{TYPES[kind]}", *x["values"])
            if len(raw) != math.prod(shape)*struct.calcsize(TYPES[kind]):
                raise ValueError(f"wrong payload size for {name}")
            buf[port["offset"]:port["offset"]+len(raw)] = raw
        else:
            struct.pack_into("<"+TYPES[kind], buf, port["offset"], x["u64"] if kind == "u64" else x)
    return buf


def execute(driver, tmp, program, data, samples, workers=1, timeout=900):
    shapes = {k: v["shape"] for k, v in data.items() if isinstance(v, dict) and "shape" in v}
    worker, evidence = build(driver, tmp, ROOT / (program+".mec"), shapes, workers)
    layout = evidence["layout"]
    out = subprocess.check_output([worker, str(layout["output_bytes"]), str(layout["scratch_bytes"]),
                                   str(workers), str(samples)], input=frame(layout, data), timeout=timeout)
    count = max(1, samples)
    times = list(struct.unpack_from(f"<{count}d", out))
    if (any(t <= 0 or not math.isfinite(t) for t in times)
            or len(out) != 8*count + layout["output_bytes"]):
        raise ValueError("invalid timing or result size")
    return evidence, times, out[8*count:]


def nbody(driver, tmp, case, samples, workers, timeout):
    evidence, times, output = execute(driver, tmp, "nbody", case.inputs, samples, workers, timeout)
    layout = evidence["layout"]
    if layout["schedule"] != "stream-reduce" or layout["element"] != "f64":
        raise ValueError("unexpected reduction schedule")
    return evidence, dict(status="ok", mode="array-aot", shape=layout["output_shape"], element="f64",
                          samples_seconds=times, values=[x for x, in struct.iter_unpack("<d", output)])
