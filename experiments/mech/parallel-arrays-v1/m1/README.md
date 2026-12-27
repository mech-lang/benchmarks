# Apple M1 N-body CPU comparison

[Scores and seconds](../results/apple-m1-qualification/nbody-m1.md) · [Raw data index](../results/apple-m1-qualification/nbody-m1.csv)

Each row uses a local implementation of the same FP64 problem. Mech is
1.000×. A score is Mech seconds divided by the implementation's seconds.
The four-worker full calls and the single-worker control use their own
Mech denominators. Blank entries have no qualified time on the listed
configuration. No published speed, estimate or short-call extrapolation
fills a blank.

## Numerical contract

The [pinned CFAL release](https://github.com/diku-dk/CFAL-bench/tree/v2026-06-16/nbody-naive)
contains programs with different initial conditions and update orders. The
Apple runs use the Futhark input generator, signed masses, zero initial
velocity, a time step of 0.1, and 1e−9 inside the squared-distance sum before
the square root. Both the position and velocity updates read the old state.
The full calls have identical body counts and step counts to the paper.

[prepare.py](prepare.py) checks the archived sources and builds inputs in a
separate directory. Adaptations align the problem and the timing boundary.
The implementation names here refer to these local CPU variants.

| Implementation | Work timed |
|---|---|
| Mech | The compiler schedules the strict FP64 reduction, position and velocity updates, and packing directly from `nbody.mec`. The timer includes allocation, worker dispatch, synchronization and output assembly. See the [compiler notes](../results/apple-m1-qualification/README.md). |
| Futhark | The archived main entry compiled with the multicore backend for full calls and the sequential C backend for one worker. |
| DaCe | The study's CPU graph and optimization passes, with the softening constant and update order changed. Time the generated OpenMP entry with ready positions, masses and velocities. Its shape-dependent allocations use a fresh handle for each size. |
| SaC | The study's Vect3D and nested reductions using the pthreads target. Match the generator, force expression, time step and update order. Move the start marker after input generation and print every position after the timer. |
| Accelerate | The study’s CPU algorithm with a CPU-only driver and the source and destination arguments reordered as described below. Force the entire output, excluding LLVM compilation and printing. The original program generates its input in the computation. |
| GNU APL | A port of the study's source loop to GNU APL 2.0. Iterate over sources, update all destinations with the same signed displacements as Mech, and advance positions before velocities. Time the loop in microseconds with the interpreter's clock and print each coordinate afterward. This is a separate implementation from Dyalog. |

[The runner](../m1_cpu.py) checks the initial state and three-step result.
A full case must match the recorded input hash and step count. It hashes
all three final coordinates of every body and compares the digest to the
original Futhark result. If the hashes differ, it recomputes the reference
and compares individual finite cells with 1e−12 absolute and relative
tolerances. The initial state must match exactly. A failed comparison
produces a diagnostic and no score. Measurements are exploratory. They
include different runtime overheads and exclude compilation and disk I/O.

## Build and run

From the parent of this directory, set `cfal` to the pinned release and
`build` to an empty, writable absolute path. Use a separate results
directory containing the validated Mech and Futhark observations.

```sh
python3 m1/prepare.py "$cfal" "$build"
```

### DaCe

Use Python 3.12 in a virtual environment with the study's
[auto-opt-fixes commit](https://github.com/spcl/dace/tree/f450dbb5c188d1ff9814755ee15d02d33214ad5c).
The local build used DaCe 0.16.1, NumPy 1.26.4, NetworkX 3.2.1,
SymPy 1.12.1, CMake 3.x and Homebrew LLVM with OpenMP. In the environment's
`dace/runtime/include/dace/reduction.h`, Clang required an explicit empty
template argument list on the dependent call
`wcr_custom<T>::template reduce_atomic<>(`. This syntax fix leaves the
arithmetic intact. The build uses strict FP flags and disables contraction.

```sh
here="$PWD"
export CC=/opt/homebrew/opt/llvm/bin/clang
export CXX=/opt/homebrew/opt/llvm/bin/clang++
export SDKROOT="$(xcrun --show-sdk-path)"
export CMAKE_PREFIX_PATH=/opt/homebrew/opt/llvm:/opt/homebrew/opt/libomp
export DACE_CONFIG="$build/dace.conf"
(cd "$build" && python "$here/m1/build_dace.py")
dace_bin="$build/.dacecache/matched_nbody_dace_cpu/build/libmatched_nbody_dace_cpu.dylib"
```

### SaC

The M1 build used the macOS arm64 SaC 2.0.0-Tintigny-85-g7dcc5 compiler
and 1.3-403-g5fed library. We unpacked the packages locally and set SAC2CRC
to a local configuration with the package prefix, updating the C optimization
flag from `-Ofast` to `-O3 -ffp-contract=off -fno-fast-math` for the program.
The OS schedules the four workers. The benchmark still uses the original
`-maxwlur 2` setting.

```sh
(cd "$build" && sac2c -t mt_pth -maxwlur 2 Vect3D.sac &&
  sac2c -t mt_pth -maxwlur 2 -O3 matched.sac -o nbody-sac)
sac_bin="$build/nbody-sac"
```

### Accelerate and APL

The [local timing driver](Main.hs) uses the archived Input and Physics
modules. In the published NBody module the first replicated operand varies
along the reduction and the second holds the destination. The second argument
to `accel` supplies the mass. This fails the three-step check against Futhark.
The [adapter](prepare.py) swaps the two arguments to `zipWith accel` so each
destination sums the source masses with the correct displacement. The CPU
package omits the CUDA backend.
Use GHC with support for the native LLVM backend, Cabal and LLVM Clang.
The M1 build used GHC 9.14.1, Cabal 3.16, Accelerate 1.4.0.0, accelerate-llvm
1.4.0.1 and accelerate-llvm-native 1.4.0.0. The local SDK was older than
the GHC runtime, so the linker resolved `_pipe2` and
`_posix_spawn_file_actions_addchdir` on the host at load time. The runner
sets `ACCELERATE_FLAGS=-fno-fast-math` and both `ACCELERATE_LLVM_NATIVE_THREADS`
and the RTS capability count to the intended worker count. The latter alone
did not limit the backend worker pool in the single-worker control.

```sh
(cd "$build" && cabal build exe:nbody-naive)
acc_bin="$(cd "$build" && cabal list-bin exe:nbody-naive)"
```

For the [APL port](nbody-gnu.apl), use GNU APL 2.0 built for arm64 with
`CXXFLAGS="-O3 -ffp-contract=off"`. The runner sets the body and step counts
at the start of a temporary script, reads the time in microseconds, and
checks all coordinates printed with 17 significant digits. Set `apl_bin` to
the interpreter path. The one-worker control cannot supply a four-worker
full score.

### Run

Use the `parallel-arrays-v1` directory. Set `out` to a new directory
containing the Mech and Futhark records from the
[original runs](../results/apple-m1-qualification/README.md). Commands write
incremental JSON records. Keep separate reports for different worker counts.

```sh
python3 m1_cpu.py dace --binary "$dace_bin" --cfal "$cfal" --full 1000 10000 100000 --output "$out/dace.json"
python3 m1_cpu.py sac --binary "$sac_bin" --cfal "$cfal" --full 1000 10000 100000 --output "$out/sac.json"
python3 m1_cpu.py accelerate --binary "$acc_bin" --cfal "$cfal" --full 1000 10000 100000 --output "$out/accelerate.json"
python3 m1_cpu.py apl --binary "$apl_bin" --cfal "$cfal" --workers 1 --controls 7 --output "$out/apl-control.json"
python3 scorecard.py "$out"
```

For other single-worker controls replace the language and executable in
the last benchmark command, use the filename `LANGUAGE-control.json`, and
rerun the scorecard generator. Each JSON includes the binary digest. The
report generator also checks dataset, worker count, platform, input digest
and reference digest before pairing measurements.
