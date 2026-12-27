"""Compare two standalone MultiGrid workers on asymmetric and mixed-scale inputs."""

import argparse
import hashlib
import json
import math
import struct
import subprocess
from pathlib import Path


def controls(n):
    values = [
        ((23 * x + 31 * y + 11 * z + 7 * x * z - 3 * y * z + 29 * x * y) % 79 - 39) / 32
        for z in range(n)
        for y in range(n)
        for x in range(n)
    ]
    yield "asymmetric", struct.pack(f"<{n**3}d", *values)
    scaled = [math.ldexp(x, (37 * i % 121) - 60) for i, x in enumerate(values)]
    yield "mixed", struct.pack(f"<{n**3}d", *scaled)


def evaluate(exe, n, cycles, data):
    output = subprocess.check_output([exe, str(n), str(cycles), "1"], input=data)
    sample, _, residual, _ = output.split()
    result = float(residual)
    if sample != b"1" or not math.isfinite(result):
        raise ValueError(f"invalid output from {exe}")
    return result.hex()


def compare_workers(previous, current, *, include_128=False):
    rows = []
    sizes = (4, 8, 16, 32, 64, 128) if include_128 else (4, 8, 16, 32, 64)
    for n in sizes:
        for kind, data in controls(n):
            digest = hashlib.sha256(data).hexdigest()
            for cycles in (1, 2, 4, 7):
                old = evaluate(previous, n, cycles, data)
                new = evaluate(current, n, cycles, data)
                if old != new:
                    raise ValueError(f"{kind}, {n}³, {cycles} cycles: {old} != {new}")
                rows.append(
                    dict(n=n, cycles=cycles, kind=kind, input_sha256=digest, previous=old, current=new)
                )
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path)
    parser.add_argument("current", type=Path)
    parser.add_argument("--include-128", action="store_true", help="also cross multiple plane tiles")
    args = parser.parse_args()
    rows = compare_workers(args.previous.resolve(), args.current.resolve(), include_128=args.include_128)
    print(json.dumps(rows, indent=2))
