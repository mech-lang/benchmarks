"""Run in the prepared directory with CXX pointing at OpenMP-enabled clang++."""
import os
import sys
from pathlib import Path

import dace

sys.path.insert(0, str(Path.cwd()))
from matched import get_nbody_dace_cpu

dace.Config.set("compiler", "cpu", "executable", value=os.environ["CXX"])
dace.Config.set("compiler", "cpu", "args",
                value="-std=c++17 -fPIC -O3 -mcpu=native -ffp-contract=off -fno-fast-math "
                      "-Wno-unused-parameter -Wno-unused-label")
graph = get_nbody_dace_cpu()
graph.compile()
header = Path(graph.build_folder) / "include" / f"{graph.name}.h"
# m1_cpu.py calls this C ABI directly. Shape, type or argument order changes
# require a new binding before any benchmark may use the generated library.
signature = ("void __program_matched_nbody_dace_cpu(matched_nbody_dace_cpuHandle_t handle, "
             "double * __restrict__ pos_mass, double * __restrict__ vel, int N, double dt, int iterations);")
if signature not in header.read_text():
    raise ValueError("unexpected DaCe ABI")
print(Path(graph.build_folder) / "build" / f"lib{graph.name}.dylib")
