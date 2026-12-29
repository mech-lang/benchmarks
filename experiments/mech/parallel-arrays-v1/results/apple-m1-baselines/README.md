# Apple M1 CPU baselines

[Full comparison](comparison.md) · [CSV](comparison.csv) · [Runner](../../baseline_cpu.py) · [Report generator](../../baseline_report.py)

Each speed is the mean time for Mech divided by the mean time for the
baseline. **Mech = 1.000×** and higher is faster. The two calls per
implementation are exploratory. Individual times appear in the JSON records.
For example, the two PBBS rectangle samples took 2.197 and 1.562 seconds.
Treat small differences cautiously.

The machine was an eight-core Apple M1 with 8 GB of shared memory on AC
power, running macOS 27.2.1. The programs ran sequentially. Both sides used
four workers for N-body and one for each other workload, as in the
[earlier M1 language comparisons](../apple-m1-qualification/mech.md).
The [published measurements](../../appendix.csv) have their own EPYC and
A30 hardware and worker counts. This run measures CPU execution only.

## Programs and checks

The programs come from [CFAL-bench at a49156d](https://github.com/diku-dk/CFAL-bench/tree/a49156d464b06840331629d88385d4777203b6e0).
The runner copies source to scratch space and records output outside each
baseline timer. It excludes building, file transport and result comparisons
from both times. The complete Mech computation runs in one Cranelift entry
per call. The two compact programs verify that the original and
bytecode-decoded artifacts produce identical objects and check the ABI before
linking. Their Rust hosts transport data and time the entry. They use the
standalone compact heap. The checked driver's limits remain unchanged.

### N-body

[Raw calls and hashes](nbody.json) · [Mech source](../../nbody-openmp.mec) · [OpenMP C](https://github.com/diku-dk/CFAL-bench/blob/a49156d464b06840331629d88385d4777203b6e0/nbody-naive/baseline-cpu/nbody.c)

The authors’ C program initializes body *i* at (*i*, 2*i*, 3*i*) with unit
mass and zero velocity. It adds 2⁻⁵³ after the square root, takes a 0.01 step
and updates position using the new velocity. The Mech source follows this
order. Earlier Futhark-based runs use a different contract. Each call starts
fresh, with 100 billion ordered interactions per problem. We reversed the
C and Mech order on the second sample. Both output hashes repeated within
each build.

GCC 16.1 used `-Ofast -mcpu=apple-m1 -fopenmp`. We replaced the release's
`-march=native -mtune=native` flags with the M1 target for both GCC-based programs.
We compared every final FP64 coordinate with relative and absolute
tolerances of 10⁻¹². At 1k and 10k bodies, the fast-math build ended with
maximum absolute differences of 52,089,199 and 2,843.63 respectively.
Only the 100k fast-math trajectory passed. Treat the two divergent ratios
as timings only. We also ran the same C program with
`-O3 -mcpu=apple-m1 -fopenmp -fno-math-errno -ffp-contract=off`.
This build reproduced every Mech coordinate bit for bit on all three sizes.
The additional rows reuse the same Mech measurements.

### Attention

[Raw calls and hashes](attention.json) · [Mech source](../../attention-f32.mec) · [Tiled C](https://github.com/diku-dk/CFAL-bench/tree/a49156d464b06840331629d88385d4777203b6e0/FlashAttention/baseline-cpu) · [NEON operations](../../m1/baselines/neon.h)

The upstream matrix kernel uses x86 AVX2. Its M1 port represents each
eight-lane FP32 vector as two four-lane NEON vectors for loads, stores,
broadcasts and fused multiply-adds. It keeps the original microkernels,
online softmax and 128 × 128 blocking. The unused BLAS include is omitted.
GCC 16.1 uses `-Ofast -mcpu=apple-m1` and OpenMP for the outer program.
Both programs warm up once. The four study inputs contain only ones.
Mech returned exactly one in every cell. The maximum absolute difference
in the C results was 6.56 × 10⁻⁷. The report rechecks the Mech input and
output hashes against the earlier FP32 qualification. Two supplemental
256-row cases with distinct lanes and two key blocks check the NEON port
against a direct FP64 softmax at both widths. The worst error was
1.79 × 10⁻⁷. The FP32 acceptance bound is 2 × 10⁻⁶ in absolute error.

### MultiGrid

[Raw calls and residuals](grid-mech.json) · [Mech source](../../multigrid-stencil.mec) · [NAS Fortran](https://github.com/diku-dk/CFAL-bench/tree/a49156d464b06840331629d88385d4777203b6e0/MG/baseline-cpu) · [Input and timing host](../../m1/baselines/grid_worker.rs)

The NAS generator and Futhark generator produce different grids. We saved
NAS's actual FP64 right-hand side after initialization, omitted its periodic
halo and fed those bytes to Mech. Each Fortran process runs its standard
startup cycle and uses the built-in benchmark timer. This includes its
initial residual and norm. It retains the release's `-O3 -fopenmp` flags
under GNU Fortran 16.1. Each Mech call starts the solve from zero and uses
the initial right-hand side directly as the first residual. We time both
calls without an additional warmup. NAS must pass verification and Mech's
final RMS residual must agree with NAS to a relative tolerance of 10⁻⁸.

Mech reads one stencil per cell and saves intermediate levels only. Each
finest-grid update adds the interpolated correction before smoothing. The
host holds one immutable copy of the input. This reduces the peak payload
for a 256³ grid from about 940 MB to 403 MB, excluding the input. The
512³ program uses the same generated object and 3 GiB of peak compact
payload. The machine used compressed
memory and swap during the large runs. Timings include memory pressure.

### Quickhull

[Raw calls and hashes](hull-mech.json) · [Mech template](../../quickhull-framed.mec) · [PBBS C++](https://github.com/diku-dk/CFAL-bench/tree/a49156d464b06840331629d88385d4777203b6e0/quickhull/baseline) · [Input and timing host](../../m1/baselines/hull_worker.rs)

Each 100-million-point file matched the release MD5 using the published
point generator and [portable random sequence](../../points_rng.c). PBBS
uses the pinned Parlay submodule with one worker, Apple Clang 17,
`-std=c++17 -O3 -Wall -pthread` and `-ffp-contract=off`. The last flag
prevents a fused operation from giving a spurious nonzero cross product
for coincident edges. Both sides load the same point pairs as doubles
before timing, warm up once and return ordered hull indices.

The runner expands 16 traversal levels in Mech source to keep large pending
partitions separate. The innermost state machine uses a dynamic stack for
deeper trees. All scans, partitions, branch choices and output assembly run
inside the timed Mech entry. The host changes the returned one-based indices
to zero-based indices after timing. We compare the full ordered sequence
with PBBS, including the choice among duplicate points. Every index matched
on all three datasets. The circle, rectangle and quadratic hulls contained
1,681, 49 and 548,157 vertices respectively.

## Reproduction

From this experiment's directory, set `mech` to the Mech checkout at
`59b24d1d0f031ea77d1719135ec37e90e4adf275` and `cfal` to the release
checkout above. Use a fresh scratch directory with several GB of free
space. The run used Python 3.14, Xcode command-line tools, GCC and GNU
Fortran 16, and the Mech checkout's Rust toolchain.

```sh
git -C "$cfal" submodule update --init -- quickhull/baseline/parlaylib
(
  cd "$mech" &&
  cargo build --locked --release -p mech-gpu --no-default-features \
    --features canonical-native-program --example polybench_qualification --example fused_qualification
)
work=$(mktemp -d)
python3 baseline_cpu.py --cfal "$cfal" --mech "$mech" --work "$work" --samples 2
python3 baseline_report.py "$work"
```

The runner also accepts individual kernels. Use the same scratch directory for
`multigrid` followed by `grid-mech`, and `quickhull` followed by `hull-mech`.
The paired JSON records include the original baseline calls. Only these
records, `nbody.json` and `attention.json` are required to regenerate the
report with `python3 baseline_report.py results/apple-m1-baselines`.
