"""Optional cross-checks against CFAL-bench v2026-06-16 using Futhark's C backend."""
import argparse
import hashlib
import json
import math
import subprocess
import tempfile
from itertools import chain
from pathlib import Path

from cases import Case, nbody_inputs, smoke_cases

PROGRAMS = {
    "nbody": ("nbody-naive/futhark/nbody.fut",
              "a5740a9c421a17b05fb4d7a52979d417c3e92c4b426fb5aaa5624bb93c390df9"),
    "multigrid": ("MG/futhark/mg.fut",
                  "0f67bb81fba6a3fa7faedef423bb6e0959d261276e7976926e4071fc390cdd35"),
    "attention": ("FlashAttention/futhark/custom-alg1-opt.fut",
                  "839a7e5fceabe32aa4a1aac96b45383d5b3098386dda7092cf601b936bf64241"),
    "quickhull": ("quickhull/futhark/quickhull.fut",
                  "56eb05caabcdadf35ca9c7c6a9d21a2a9de211ae90de10e81af2f366acbf618d"),
}


def compile_reference(tree, kernel, directory):
    name, sha256 = PROGRAMS[kernel]
    source = tree / name
    if hashlib.sha256(source.read_bytes()).hexdigest() != sha256:
        raise ValueError(f"expected CFAL-bench v2026-06-16 source for {name}")
    exe = Path(directory) / kernel
    subprocess.run(["futhark", "c", source, "-o", exe], check=True)
    return exe


def evaluate(exe, entry, *args, options=()):
    data = " ".join(json.dumps(arg, allow_nan=False) for arg in args)
    text = subprocess.check_output([exe, "-e", entry, *options], input=data, text=True)
    return json.loads(text.replace("f64", "").replace("f32", ""))


def rows(spec):
    width = spec["shape"][1]
    cells = list(map(float, spec["values"]))
    return [cells[i:i + width] for i in range(0, len(cells), width)]


def study_nbody(exe, n, steps):
    # The checked backend may reject a full problem on resource grounds. Defer
    # the 100-billion-interaction reference until it returns a candidate.
    p = evaluate(exe, "mk_positions", n)
    m = evaluate(exe, "mk_masses", n)
    return Case("nbody", f"{n}x{steps}", nbody_inputs(p, m, steps), [])


def nbody_result(exe, data, samples=0):
    timing = exe.with_suffix(".times")
    options = ["-r", str(samples), "-t", timing] if samples else []
    result = evaluate(exe, "main", data["iterations"]["u64"], data["delta"],
                      rows(data["P"]), data["M"]["values"], options=options)
    times = [int(t) / 1e6 for t in timing.read_text().splitlines()] if samples else []
    if len(times) != samples or any(t < 0 for t in times):
        raise ValueError("invalid Futhark runtime file")
    return list(chain.from_iterable(result)), times


def attention_result(exe, data):
    # main64 requires width 64 and a multiple of 1024 keys. Use one extra
    # coordinate to mask the padding. Real dot products are unchanged and
    # exp(-10000 - peak) rounds to zero for these controls.
    n, d = data["Q"]["shape"]
    if d >= 64 or n > 1024:
        raise ValueError("expected a small attention control")

    def pad(name):
        cells = [row + [0.0] * (63 - d) + [float(name == "Q")] for row in rows(data[name])]
        dummy = [0.0] * 63 + [-10000.0 if name == "K" else 0.0]
        return cells + [dummy] * (1024 - n)

    q = pad("Q")
    blocks = [q[i:i+64] for i in range(0, 1024, 64)]
    output = evaluate(exe, "main64", blocks, pad("K"), pad("V"))
    return [cell for row in list(chain.from_iterable(output))[:n] for cell in row[:d]]


def crosscheck(case, exe):
    data = case.inputs
    if case.kernel == "nbody":
        actual, _ = nbody_result(exe, data)
    elif case.kernel == "multigrid":
        n = data["size"]["u64"]
        cells = data["B"]["values"]
        lines = [cells[i:i+n] for i in range(0, n**3, n)]
        cube = [lines[i:i+n] for i in range(0, n**2, n)]
        actual = [evaluate(exe, "mgSAC", data["iterations"]["u64"], cube)]
    elif case.kernel == "attention":
        actual = attention_result(exe, data)
    elif case.kernel == "quickhull":
        points = rows(data["P"])
        actual = [points.index(p) + 1 for p in evaluate(exe, "main", points)]
    else:
        raise ValueError(case.kernel)
    tol = 2e-6 if case.kernel == "attention" else 1e-12
    if len(actual) != len(case.expected) or any(
            not math.isclose(a, b, rel_tol=tol, abs_tol=tol)
            for a, b in zip(actual, case.expected)):
        raise ValueError(f"{case.kernel} {case.name} disagrees with CFAL")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cfal", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        for kernel in PROGRAMS:
            binary = compile_reference(args.cfal, kernel, tmp)
            for case in smoke_cases():
                if case.kernel != kernel:
                    continue
                # The upstream implementation keeps an interior vertex on a line.
                if kernel == "quickhull" and case.name == "line":
                    print(kernel, case.name, "skipped (different collinear convention)")
                    continue
                crosscheck(case, binary)
                print(kernel, case.name, "passed")
