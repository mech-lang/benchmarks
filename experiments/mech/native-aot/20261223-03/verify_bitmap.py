"""Compare the standalone SIMD bitmap to an unconditional scalar Mech loop."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
SIZES = (*range(129), *range(191, 202), *range(509, 516), 959, 1000, 1024,
         1025, 1103, 1601, 2047, 2048, 3001, 4096, 16000)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(compiler, build):
    recipes = json.loads((build / "build.json").read_text())
    program = recipes["programs"]["mandelbrot"]
    candidate = build / "mandelbrot/app"
    reference = HERE / "unconditional.mec"
    if digest(candidate) != program["binary_sha256"]:
        raise ValueError("Candidate does not match the build manifest")
    if digest(compiler) != recipes["compiler_files"]["mech-native-map"]:
        raise ValueError("Compiler does not match the build manifest")
    settings = {k: v for k, v in os.environ.items() if not k.startswith("MECH_")}
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        host = work / "main.c"
        obj = work / "main.o"
        scalar = work / "scalar"
        subprocess.run([compiler, reference, "emit-cranelift", host, obj, "--square-document"],
                       check=True, env=settings)
        subprocess.run(["cc", "-O3", "-mcpu=native", "-ffp-contract=off", host, obj,
                        "-lm", "-pthread", "-o", scalar], check=True, env=settings)
        checks = []
        for n in SIZES:
            def image(path):
                return subprocess.check_output([path, str(n), "3"], timeout=60, env=settings)
            expected = image(scalar)
            actual = image(candidate)
            if actual != expected:
                raise ValueError(f"Different output at width {n}")
            checks.append(dict(width=n, bytes=len(actual), sha256=hashlib.sha256(actual).hexdigest()))
        return dict(compiler_revision=recipes["compiler_revision"],
                    program_sha256=program["source_sha256"], reference_sha256=digest(reference),
                    candidate_binary_sha256=digest(candidate), reference_object_sha256=digest(obj),
                    cases=checks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path, help="mech-native-map from the recorded build")
    parser.add_argument("build", type=Path, help="Directory containing build.json and mandelbrot/app")
    args = parser.parse_args()
    with open("/tmp/mech-clbg-timing.lock", "a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        print(json.dumps(verify(args.compiler.resolve(), args.build.resolve()), indent=2))
