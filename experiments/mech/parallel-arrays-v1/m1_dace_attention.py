"""Run the released DaCe CPU graph on the same FP32 matrices as Mech and NEON."""
import argparse
import ctypes
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from attention_order_check import inputs
from baseline_cpu import REVISION, checked_time, metadata, save
from run import digest, file_digest

PROGRAM = "FlashAttention/dace/flash_attention_dace_cpu.py"
SOURCE = "252df46174f757024e7677444bfaaeba9a6e7d1e8cf69c4102e184c2d825f7f4"
BLOCK = 128


def compile_cpu(args, tmp):
    # The prepared DaCe environment has LLVM OpenMP and the same pinned
    # auto-opt-fixes build as the N-body tests. Only configure BLAS discovery.
    import importlib.util
    import dace
    from dace.libraries.blas.environments.openblas import OpenBLAS
    source = tmp / "flash_attention_dace_cpu.py"
    source.write_bytes(subprocess.check_output(["git", "show", f"{REVISION}:{PROGRAM}"], cwd=args.cfal))
    if file_digest(source) != SOURCE:
        raise ValueError("changed DaCe CPU program")
    spec = importlib.util.spec_from_file_location(source.stem, source)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    blas = args.blas / "lib/libopenblas64_.dylib"
    handle = ctypes.CDLL(str(blas))
    if handle.openblas_get_num_threads64_() != 1:
        raise ValueError("OpenBLAS is not single-threaded")
    OpenBLAS.cmake_packages = []
    OpenBLAS.cmake_variables = {}
    OpenBLAS.cmake_libraries = staticmethod(lambda: [str(blas)])
    OpenBLAS.cmake_includes = [str(args.blas / "include")]
    OpenBLAS.cmake_link_flags = []
    dace.Config.set("compiler", "cpu", "executable", value=os.environ["CXX"])
    dace.Config.set("compiler", "cpu", "args", value=(
        "-std=c++17 -fPIC -O3 -mcpu=native -ffp-contract=off -fno-fast-math "
        "-Wno-unused-parameter -Wno-unused-label -Dcblas_sgemm=cblas_sgemm64_ -Dcblas_somatcopy=cblas_somatcopy64_"))
    graph = mod.get_flash_attention_dace_cpu()
    lib, = [path for path in (tmp / ".dacecache").glob("*/build/lib*.dylib")
            if not path.name.startswith("libdacestub_")]
    if "cblas_sgemm64_" not in subprocess.check_output(["nm", "-u", lib], text=True):
        raise ValueError("missing single-threaded OpenBLAS kernel")
    return graph, dict(source_sha256=SOURCE, dace_version=dace.__version__, executable_sha256=file_digest(lib),
                       blas_sha256=file_digest(blas), block=BLOCK)


def run(args, tmp):
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
        os.environ[name] = "1"
    os.environ["OMP_DYNAMIC"] = "FALSE"
    os.environ["DACE_CONFIG"] = str(tmp / "dace.conf")
    os.chdir(tmp)
    import numpy as np
    data = metadata(args, 1)
    ref = json.loads((args.work / "attention.json").read_text())
    # Python 3.12 omits the executable format suffix added by Python 3.14.
    if (data["system"].removesuffix("-Mach-O") != ref["system"].removesuffix("-Mach-O")
            or any(data[k] != ref[k] for k in ("cpu", "power", "workers", "cfal"))):
        raise ValueError("different machine or settings")
    func, info = compile_cpu(args, tmp)
    data.update(**info, controls=[])
    for row in [{"n": 256, "d": 64}, {"n": 256, "d": 128}, *ref["runs"]]:
        n, d = row["n"], row["d"]
        mixed = n == 256
        payload, _ = inputs(n, d, mixed)
        q, k, v = [a.copy() for a in np.frombuffer(payload, dtype=np.float32).reshape(3, n, d)]
        result = np.empty_like(q)
        if mixed:
            score = q.astype(np.float64) @ k.astype(np.float64).T
            exp = np.exp(score - score.max(axis=1, keepdims=True))
            expected = (exp @ v) / exp.sum(axis=1, keepdims=True)
        else:
            expected = np.ones_like(q)
            if digest(payload) != row["input_sha256"] or digest(expected.tobytes()) != row["output_sha256"]:
                raise ValueError("different full problem")
        times, errors = [], []
        for _ in range(3):
            result.fill(np.nan)
            start = time.perf_counter()
            func(Q=q, K=k, V=v, O=result, N=n, d=d, Ti=BLOCK, Tj=BLOCK)
            times.append(checked_time(time.perf_counter() - start))
            error = float(np.max(np.abs(result - expected)))
            if not error <= 2e-6:
                raise ValueError(f"invalid output {n} {d} {error}")
            errors.append(error)
        record = dict(n=n, d=d, warmup=times[0], seconds=times[1:], input_sha256=digest(payload),
                      output_sha256=digest(result.tobytes()), max_abs_error=max(errors))
        data["controls" if mixed else "runs"].append(record)
        print(n, d, times, max(errors), flush=True)
        save(args, data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("mech", "work", "cfal", "blas"):
        parser.add_argument("--" + option, type=lambda p: Path(p).resolve(), required=True)
    parser.set_defaults(kernel="dace-attention")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        run(args, Path(folder))
