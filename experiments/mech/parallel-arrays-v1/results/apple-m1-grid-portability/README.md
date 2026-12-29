# One MultiGrid program on the M1 CPU and GPU

The [same 71 lines of Mech](../../multigrid-typed.mec) solved NAS classes
A, B and C on one CPU worker, four CPU workers and Metal. The final
FP64 residual matched bit for bit on all three targets and in the
handwritten Metal solver. The four-worker NAS Fortran reference passed
its own verification on all three inputs.

[Checked ratios](ratios.csv) · [One worker, archived](../apple-m1-grid-layout/order-repeat.json) · [Four workers](cpu.json) · [Metal](gpu.json) · [Build hashes](build.json) · [Controls](controls.json) · [Initial comparison](initial/ratios.csv)

## Results

The first four ratios divide the comparison time by Mech time on the
same target. **Above 1.000× favors Mech.** The device-only ratio uses
GPU execution time. The last column compares the two Mech targets and
shows how much longer Metal took than four CPU workers.

| Class | Grid | Cycles | NAS, one worker (archived) | NAS, four workers | Handwritten Metal | Metal device only | Mech GPU / four CPU workers |
|:---|---:|---:|---:|---:|---:|---:|---:|
| A | 256³ | 4 | 1.039× | 1.086× | 1.094× | 1.360× | 4.170× |
| B | 256³ | 20 | 1.074× | 1.346× | 1.165× | 1.374× | 4.898× |
| C | 512³ | 20 | 1.207× | 1.406× | 0.928× | 1.367× | 3.940× |

Using the [paired coverage rule](../../README.md#paired-cpu-and-gpu-coverage)
locally, the lower of the four-worker and Metal ratios is **1.086× on A,
1.165× on B and 0.928× on C**. All three clear 80% of both local
baselines. A and B also clear 100%. These measurements are specific to
the M1 and do not change the paper's EPYC and A30 scores.

Mean elapsed seconds per solve include the host work for each GPU path.
Both GPU implementations use software FP64 on this M1. Four CPU workers finished
each solve sooner.

| Class | NAS, four workers | Mech, four workers | Handwritten Metal | Mech Metal |
|:---|---:|---:|---:|---:|
| A | 0.203 | 0.187 | 0.853 | 0.780 |
| B | 0.929 | 0.690 | 3.939 | 3.380 |
| C | 12.111 | 8.614 | 31.482 | 33.933 |

On C, Mech spent 22.45 s executing GPU commands, compared with 30.70 s
for handwritten Metal. The remaining elapsed time was 11.48 s for Mech
and 0.78 s for the handwritten solver. That gap includes allocation,
host processing and time between commands. It accounts for the change
in ranking when timing the entire solve.

## Launch order and memory

Each ratio uses only pairs that ran in the specified order. Peak array
storage counts the largest live Mech payload. It excludes the immutable
input (128 MiB on A and B, 1,024 MiB on C), idle buffers and any staging
copies. The last two columns sum the system-wide swap-out page counts
over all launches of each implementation, converted to MiB. Other
processes can contribute to these counts.

| Class | Target | Comparison first | Mech first | Peak Mech arrays (MiB) | Swap-outs, comparison (MiB) | Swap-outs, Mech (MiB) |
|:---|:---|---:|---:|---:|---:|---:|
| A | CPU | 1.084× | 1.088× | 308 | 0.0 | 0.0 |
| A | GPU | 1.099× | 1.089× | 400 | 0.0 | 0.0 |
| B | CPU | 1.332× | 1.361× | 308 | 0.0 | 0.0 |
| B | GPU | 1.161× | 1.170× | 400 | 0.0 | 0.0 |
| C | CPU | 1.322× | 1.499× | 2,464 | 0.0 | 0.0 |
| C | GPU | 0.927× | 0.928× | 3,200 | 111.6 | 2,525.9 |

## Why the allocation policy changed

In the [initial run](initial/gpu.json) at `e4ae368aa8`, the
handwritten Metal ratios were **1.070× on A, 1.164× on B and 0.420× on C**.
The device-only ratio on C was 1.360×. Mech took 87.07 s and 62.05 s for
the two complete C solves. During those processes the system swapped out
16,106.6 MiB.

A short diagnostic run showed that a small temporary could occupy part
of a spare 1 GiB buffer, forcing the next large result to allocate another
1 GiB. The compact runtime now keeps up to eight mappings when using
shared device storage. It skips buffers at least four times the requested
size when placing a small allocation. The original four-mapping CPU
policy stays in place. Across the large-grid dispatches sampled in short
replays, the largest observed total size of shared Metal allocations,
including the input, fell from 5,120 MiB to 4,544 MiB.

After the change the mean Mech Metal time on C went from 74.56 s to
33.93 s. The system swapped out 2,525.9 MiB during the two new Mech runs.
We used the C input to tune the policy, so this is an in-sample result.
Both complete rounds used byte-identical Mech objects and the same
handwritten shader. The changed allocator is part of the linked runtime.
The [initial CPU timings](initial/cpu.json), [build](initial/build.json)
and [controls](initial/controls.json) are also preserved.

## Scope of the comparison

The [typed V-cycle](../../multigrid-typed.mec) has 71 nonblank, noncomment
lines. One dynamic object per target handles all three NAS classes, both
smoothers and all 48 controls. Each original and decoded artifact produced
identical object bytes. The one-worker object also matches the
[earlier paired run](../apple-m1-grid-layout/README.md), which supplies
the one-worker column. The new measurements use four CPU workers and
Metal on an 8 GB Mac mini with an Apple M1 on AC power.

Each launch runs in a fresh process. The [runner](../../grid_portability.py)
times one complete solve, including initialization of the solution, every
V-cycle and the final root mean square (RMS) residual. Loading the right-hand
side, compiling, linking and writing results are outside the timers. The
pinned NAS executable generates the input before each group. The runner
checks the SHA-256 of the input and executable, the NAS self-test and the
observed thread count. It repeats each pair in the opposite order. A and B
have four launches per CPU implementation. C and all GPU comparisons have
two launches per implementation. Each ratio divides the arithmetic means.
The sample counts are too small to establish timing uncertainty across
machines or runs.

## What executes on each target

The CPU compiler emits Cranelift code for the same array expressions and
state transitions on both schedules. Four-worker mode assigns disjoint
intervals of selected planes, rows and complete bands to workers. The
caller participates. Every worker has its own temporary storage. A join
combines arithmetic bounds and preserves a failure in any partition.
Small grids stay serial. The [CPU records](cpu.json) include the peak team
size and parallel batch count for each Mech launch.

On Metal the generated program runs restriction, interpolation and the
residual and smoothing stencils on the GPU at every level from side 4 up
to the finest grid. Each [Metal record](gpu.json) contains counts keyed by
side and operation. The [report](../../grid_portability_report.py) checks
one restriction (3), one expansion (4) and two regular or in-place stencils
(2 or 5) per level and cycle, plus one extra residual on the finest grid.
Mech keeps the eight-cell base case, control flow, stack management, guard
checks and final ordered RMS on the CPU.

The compiler identifies periodic shifts and complete even/odd selections
from the expression graph. It emits only retained cells for restriction.
For interpolation one thread computes all eight output phases directly
from the compact input. A regular stencil carries common expressions
through up to 16 consecutive planes. Each thread flags arithmetic errors
and reports whether the output magnitude stayed below 2³². Larger outputs
require a new bound scan before reuse. An exclusive last-use input can
serve as the output when all its reads are pointwise and the other inputs
are disjoint. The Metal bridge retains shared allocations until the compact
heap releases them. These decisions use the array operations, shape,
value bounds and ownership of the inputs.

The [handwritten kernels](../../m1/gpu/MultiGrid.metal) and
[Swift solver](../../m1/gpu/MultiGrid.swift) implement the same equations
independently. They store one residual and one correction per level, use
one thread per output, keep the side-two stencil on the GPU and submit one
command buffer per V-cycle. The final RMS uses an ordered CPU sum. Both
Metal paths share the compiler's integer binary64 primitives. The M1 runs
FP64 in software. This comparison makes no claim about hardware FP64 or
the paper's NVIDIA GPU.

Both GPU timers include scratch allocation, command encoding, device
execution, synchronization and the scalar reduction. Both use an input
buffer loaded before timing. Mech prepares its pipelines with a separate
zero-valued 8³ problem. The runner rejects any additional pipeline build
inside a timed call. The handwritten host compiles the four kernels before
its timer. The CSV separately reports summed command-buffer GPU time.
That diagnostic omits the gaps between submissions and the host work.

## Correctness and reproduction

Every measured Mech and handwritten Metal result must match the exact
FP64 bits of the archived Mech RMS. NAS uses its own reduction order.
Its RMS must pass the NAS verification and agree with the pinned NAS
reference within 10⁻⁸ relative error. These checks compare the scalar
output of the program. The [48 controls](controls.json) exercise
asymmetric and mixed-scale data at sides 4 through 128 for 1, 2, 4 and 7
cycles on all four implementations. The compiler regression suite also
checks individual grid cells, periodic seams, partial bands, overflow,
large finite values, signed zeros and subnormals.

Use compiler revision `94dd6ff9519c0f70c1caec8161012460c6e6985e` of
`mech-lang/mech`. Follow the [release driver and NAS setup](../apple-m1-full-draft16/README.md#reproduction).
Set `mech` to the absolute compiler checkout and `nas` to the folder
containing the three instrumented `mg.*.x` binaries. From
`experiments/mech/parallel-arrays-v1` run the following commands.

```sh
python3 "$mech/scripts/test-compact-grid.py" "$mech/target/release/examples/polybench_qualification" --metal
out=$(mktemp -d)
python3 grid_portability.py --mech "$mech" --native "$nas" --work "$out"
python3 grid_portability_report.py "$out" --recompile "$mech" > "$out/ratios.csv"
python3 -m unittest -q test_grid_portability
```

The report command recompiles all targets. It checks the compiler
and runtime revision, the CPU objects,
the object containing the generated shaders, the bridge, the arithmetic
source and the handwritten shader. The linked executables can include
temporary paths. For the saved comparison, pass
`results/apple-m1-grid-portability` as the report directory. The unit
tests read that archive.
