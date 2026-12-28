"""Qualify the integer binary64 Metal recurrence against the strict Mech CPU."""
import argparse
import json
from pathlib import Path
import random
import struct
import subprocess
import tempfile

import array_cpu
from run import ROOT, digest, file_digest


def execute(driver, runner, folder, source, n, steps, mixed):
    rng = random.Random(54792)
    data = dict(P=dict(shape=[n, 3], values=([rng.uniform(-1, 1) for _ in range(3*n)]
                        if mixed else [float(i*j) for i in range(n) for j in (1, 2, 3)])),
                M=dict(shape=[n, 1], values=([rng.uniform(-1, 1) for _ in range(n)]
                        if mixed else [1.0]*n)),
                delta=0.0001 if mixed else 0.01, count=dict(u64=n), iterations=dict(u64=steps))
    shapes = {k: v["shape"] for k, v in data.items() if isinstance(v, dict) and "shape" in v}
    worker, build = array_cpu.build(driver, folder, source, shapes, 1)
    layout = build["layout"]
    frame = array_cpu.frame(layout, data)
    args = [worker, str(layout["output_bytes"]), str(layout["scratch_bytes"]), "1", "0"]
    cpu = subprocess.check_output(args, input=frame, timeout=120)[8:]
    subprocess.run([driver, source, folder, "metal-f64", json.dumps(shapes)], check=True,
                   stdout=subprocess.DEVNULL)
    plan = folder / "plan.json"
    metal = json.loads(plan.read_text())
    if metal["layout"]["inputs"] != layout["inputs"]:
        raise ValueError("different input frames")
    def dispatch(buf):
        return subprocess.run([runner, plan], input=buf, capture_output=True, timeout=120)
    actual = dispatch(frame)
    if actual.returncode or len(cpu) != n*24 or actual.stdout != cpu:
        raise ValueError(f"Metal output mismatch at {n} on {source.name}: {actual.stderr[:800]}")
    device, elapsed = actual.stderr.decode().strip().splitlines()[-1].split(" GPU seconds ")
    if not float(elapsed) > 0:
        raise ValueError("missing GPU execution time")
    if n == 17 and steps == 3:
        for port, value in [("count", n+1), ("P", float("nan")), ("P", 1e300)]:
            bad = frame.copy()
            offset = next(x["offset"] for x in layout["inputs"] if x["name"] == port)
            struct.pack_into("<Q" if port == "count" else "<d", bad, offset, value)
            rejected = dispatch(bad)
            reason = "invalidFrame" if port == "count" else "arithmetic"
            if (rejected.returncode != 1 or rejected.stdout or
                    rejected.stderr.decode().strip() != f"Mech stream failed {reason}"):
                raise ValueError(f"unexpected result on invalid {port} payload: {rejected.stderr[:200]}")
    return dict(program=source.name, source_sha256=file_digest(source), n=n, steps=steps,
                mixed=mixed, device=device, input_sha256=digest(frame), shader_sha256=digest(metal["source"].encode()),
                cpu_sha256=digest(cpu), gpu_sha256=digest(actual.stdout), gpu_seconds=float(elapsed))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mech", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    driver = args.mech / "target/release/examples/fused_qualification"
    host = args.mech / "hosts/gpu/src/array_aot/metal/MetalStream.swift"
    with tempfile.TemporaryDirectory() as tmp:
        runner = Path(tmp) / "stream"
        subprocess.run(["swiftc", "-parse-as-library", host, "-o", runner], check=True)
        report = dict(driver_sha256=file_digest(driver), host_sha256=file_digest(host), runs=[])
        for name in ("nbody-openmp.mec", "nbody.mec"):
            for n, steps, mixed in [(17, 0, True), (17, 3, True), (128, 5, True), (1000, 2, False)]:
                with tempfile.TemporaryDirectory(dir=tmp) as t:
                    row = execute(driver, runner, Path(t), ROOT / name, n, steps, mixed)
                report["runs"].append(row)
                print(name, n, steps, row["gpu_sha256"][:10], flush=True)
                args.output.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
