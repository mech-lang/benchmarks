# Full parallel array benchmark

[All tables](comparison.md) · [Interactive chart](index.html) · [Local CSV](local.csv) · [Paper CSV](paper.csv) · [Other local programs](languages.csv)

**Mech finished ahead on all 13 one-worker inputs by elapsed time.**
Eleven optimized native results passed the output checks. The fast-math
OpenMP C program diverged at 1,000 and 10,000 bodies. All Mech N-body
outputs matched strict C bit for bit. Keep the fast and strict C results
separate. Switching C builds reuses the same Mech samples.

## Reading the chart

Here the native program is 1×. Mech speedup equals mean native seconds
divided by mean Mech seconds. A 1.38× speedup means 38% more throughput
and about 28% less time. Earlier reports often put Mech at 1×.
[local.csv](local.csv) contains both directions and the original mean
native time, where the worker count matches. None of the local ratios
uses a published time.

MultiGrid C shows why the control matters. Mech averaged 15.66 s and
NAS Fortran averaged 21.62 s. NAS ranged from 16.56 to 24.70 s. The
speedup is 1.38× for those means and 1.03× against the earlier 16.15 s
NAS mean. Class B has the smallest mean advantage among the validated
optimized comparisons. Its two sample ranges overlap.

## The published study

[Comparing parallel functional array languages](https://doi.org/10.1016/j.jpdc.2026.105375)
compares Accelerate, APL, DaCe, Futhark and SaC with optimized native
implementations. The authors used two 16-core AMD EPYC 7313 processors
and an NVIDIA A30. Their procedure allows up to five warmups and calls
for at least ten timed runs with a relative standard error below 3%.
The present Apple M1 samples are exploratory. Mech has no score on
either published machine.

The [long CSV](paper.csv) includes all 234 slots from Appendix A. There
are 196 measured results and 38 unreported slots. Empty memory fields
indicate unreported memory, even where a time is available. Memory is
peak main memory for CPU programs or peak device memory for GPU programs,
in MiB. Accounting varies by implementation. The 95% confidence intervals
come from the authors. The [extractor](../../paper_results.py) checks
every mean and missing entry against [appendix.csv](../../appendix.csv).

A higher GFLOP/s value wins for N-body, MultiGrid and Attention. Quickhull
uses elapsed seconds and lower wins. The paper treats each input and
target separately and can select a different language for each one.
The three GPU Quickhull rows have no baseline. Their absolute measurements
remain visible. Only the other 36 rows have relative speeds.

| Means used | EPYC 1 core | EPYC 32 cores | A30 | Total |
|---|---:|---:|---:|---:|
| Appendix A | 10/13 | 5/13 | 6/10 | 21/36 |
| Rounded Tables 5–8 | 10/13 | 7/13 | 6/10 | 23/36 |

Section 10.3 reports 23 matches or wins. The authors describe using
unrounded measurements. The printed appendix and main tables give
different counts. In the appendix, 32-core N-body at 1k gives 198.73
for DaCe against 199.40 and 10k gives 558.51 for SaC against 559.25.
The main tables show both as ties. The chart uses the more precise
Appendix A means. [Portability analysis](../../README.md#paired-cpu-and-gpu-coverage)
asks a different question about retaining a single source across targets.

## Apple M1 measurements

Each pair used the same machine, power source, operating system, input
and worker count. The M1 has four performance and four efficiency cores
and 8 GB of shared memory. One worker means a single software worker.
We did not pin the OS scheduler. The [native build notes](../apple-m1-baselines/README.md)
give compiler flags, adaptations and the exact timing boundaries. Programs
ran sequentially. Compilation, input transport and result checks were
outside the timers. MultiGrid and Quickhull run as standalone compact
native entries. These results do not establish checked execution under
the ordinary driver limits or GPU execution.

* [N-body, one worker](nbody-1c.json) uses one fresh process per build
  and size, with 100 billion directed interactions per call. Mech ran
  before fast C. [Strict C](nbody-strict-1c.json) ran in a separate pass.
  Each output was checked against the corresponding four-worker hash.
  [Four workers](../apple-m1-ordered-scans/nbody.json) uses the preceding
  two calls per implementation on this compiler revision in reversed order
  for the fast C pair. The C contract has unit masses, a step of 0.01
  and an update using the new velocity.
* [MultiGrid](grid-mech.json) uses the NAS right-hand side. We retained
  the first two calls per side and added [both launch orders](recheck.json)
  four times for A, six for B and twice for C. Every NAS run had to pass
  verification. Mech residuals agreed within 1e−8 relative and repeated
  bit for bit. The repeat records include system-wide page count changes.
* [Attention](attention.json) uses uniform FP32 matrices at all four
  published shapes, plus nonuniform checks at both widths. The native
  kernel is the study's tiled C implementation ported to NEON. A warmup
  preceded each pair of calls. The [reverse order](recheck.json) supplied
  two more calls each. The maximum allowed absolute error is 2e−6.
* [Quickhull](../apple-m1-ordered-scans/quickhull.json) uses the preceding
  runs on three sets of 100 million points. Two calls per side after a
  warmup in each order give four samples each. Every vertex index matched
  PBBS in order. The timed Mech revision was `925ab18964`. Re-emitting
  the same program at `b9f8a2cb95`, the revision used for N-body, Attention
  and MultiGrid, produced an identical object with SHA-256
  `615dfdd2ce61343cbf6f92353629e4f5d51c2e87a5f06a9868b494c3a64eb368`.

The reported rates follow the study's nominal operation counts. For
N-body use `(19 n² + 12 n) t`, for MultiGrid use `58 t n³` and for
Attention use `N² (4 d + 5)`. These count the specified work even
when the compiler removes duplicate arithmetic.

## What happened to memory on Class C

A 512³ FP64 array alone needs 1 GiB, eight times as much as a 256³
array. Mech's [compact heap](grid-mech.json) peaked at 2.5 GiB of live
numeric payload, in addition to the immutable 1 GiB input, host and
runtime overhead. The paper lists 7,424 MiB of peak memory for the
single-core Futhark C run on EPYC. These counters have different scopes.

The [four order-controlled C repeats](recheck.json) recorded no swapouts
during Mech or NAS. During those four Mech runs the system compressed
27.6 GiB of pages in total. During the four NAS runs it compressed
130.7 GiB. This counts repeated page activity across all applications,
including setup. It measures neither peak program memory nor disk traffic.
The separate Futhark Class C run paged heavily and reached the 900 s
limit after loading the input. It returned neither a completed time nor a
verified residual. The measurement stays blank. We did not use the
timeout as a performance result.

## Other M1 language runs

[Local language data](languages.csv) names the input profile and evidence
for each row. The [earlier signed-mass measurements](../apple-m1-qualification/nbody-m1.md)
cover Mech, Accelerate, DaCe, Futhark and SaC on four workers. They use
a different N-body problem with signed masses, 0.1 steps, different
softening and the incoming velocity for the position update. None of
the OpenMP timings enters that comparison. GNU APL has only a short
control. [Implementation changes](../../m1/README.md) describe the local
adapters. The published APL column stays separate.

We reused [the Futhark Attention calls](../apple-m1-qualification/array-attention-full.json)
after checking every full input and result hash. For MultiGrid and
Quickhull, [the Futhark C runner](../../m1_references.py) compiles the
release sources. It reads the exact NAS right-hand sides used by the
current Mech program. These differ from the earlier Futhark generator.
Each grid has one cold attempt. The Quickhull entry receives exact FP64
conversions of the unsigned point coordinates in the PBBS data. It
warms up once before the timed call. Checks compare every ordered pair
with the points selected by PBBS. [Raw results](futhark.json) include
system-wide compression and swap counter changes. Large runs on this
8 GB machine can be dominated by paging. One call cannot establish a
repeatable speedup.

Futhark matched both 256³ grid residuals and every coordinate in the
circle and rectangle hulls. Those two 100-million-point hull runs
experienced paging, including during warmup. The quadratic run hit
the 2 GiB free-disk guard while macOS was allocating swap. It has no
completed Futhark result. Its separate Mech and PBBS checks compare
548,157 ordered indices. Along with the three signed-mass N-body runs
and four Attention sizes, the local Futhark results cover 11 of 13
full inputs across two different input profiles.

The [DaCe Attention run](dace-attention.json) uses the released CPU graph
with automatic optimization and 128 × 128 tiles. We chose this tile size to
match the native control. The upstream script explores multiple tile
sizes on random matrices. The [M1 driver](../../m1_dace_attention.py) uses
the same uniform Q, K and V as the M1 native tests. It checks nonuniform
256-row controls at both widths against FP64 softmax. One warmup precedes
two timed calls per size. The timer covers the generated entry invoked from
Python with inputs and output storage ready. OpenMP and OpenBLAS each use
one thread. The build selects the Homebrew 64-bit integer OpenBLAS ABI for
matrix multiplication and transpose. The computation graph is unchanged.

## Regenerating the tables

From the experiment directory, the saved records are sufficient to build
the chart offline with Python 3.10 or later.

```sh
python3 full_report.py
python3 -m unittest -q
```

To check the extraction using the journal PDF, keep its layout and
compare the regenerated table with the committed copy.

```sh
pdftotext -layout "$paper" "$work/paper.txt"
python3 paper_results.py "$work/paper.txt" --output "$work/paper.csv"
cmp "$work/paper.csv" results/apple-m1-full/paper.csv
```

For local timing, start from the [native setup](../apple-m1-baselines/README.md#reproduction)
and the [ordered runs](../apple-m1-ordered-scans/README.md#reproducing-the-comparison).
Use separate scratch space. The one-worker runner checks the hashes of the
same driver, fast and strict binaries used in the four-worker run. The
reference check needs the ordered PBBS vertex files from the native setup.
The repeat runner checks the executable and input hashes before timing.
Use `$work` for new results, `$ordered` for the four-worker build folder
and `$earlier` for the original native build folder. Run commands in order
so the programs never compete for CPU time.

```sh
for kernel in multigrid grid-mech attention
do
  python3 baseline_cpu.py --cfal "$cfal" --mech "$mech" --work "$work" --samples 2 --kernel "$kernel"
done
python3 m1_recheck.py --work "$work" --mech "$mech"
python3 m1_serial.py --work "$work" --mech "$mech" --openmp "$ordered/nbody/optimized"
python3 m1_references.py --work "$work" --mech "$mech" --cfal "$cfal" --pbbs "$earlier/quickhull"
python3 m1_serial.py --work "$work" --mech "$mech" --openmp "$ordered/nbody/strict" --strict
```

For DaCe, use the [prepared Python 3.12 environment](../../m1/README.md#dace)
with LLVM, OpenMP, CMake, the release's DaCe version and Homebrew
OpenBLAS 0.3.34 with 64-bit integers. The runner reads the pinned Python
source directly from the CFAL Git checkout.

```sh
export CC=/opt/homebrew/opt/llvm/bin/clang
export CXX=/opt/homebrew/opt/llvm/bin/clang++
export SDKROOT="$(xcrun --show-sdk-path)"
export CMAKE_PREFIX_PATH=/opt/homebrew/opt/llvm:/opt/homebrew/opt/libomp
python m1_dace_attention.py --work "$work" --mech "$mech" --cfal "$cfal" --blas /opt/homebrew/opt/openblas64
```
