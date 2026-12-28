# Full parallel array benchmark

The [Draft 16 repeat](../apple-m1-full-draft16/README.md) covers all 13
CPU inputs, including a lower-memory version of the original MultiGrid
arithmetic. The historical results below use the handwritten stencil
and separable transfers, which can round differently.

The [Draft 16 attention measurements](../apple-m1-attention-draft16/README.md)
cover the same FP32 source with the new range checks on both CPU teams and
the GPU. The measurements below use their original compiler revisions.

[All tables](comparison.md) · [Interactive chart](index.html) · [Local CSV](local.csv) · [Paper CSV](paper.csv) · [Other local programs](languages.csv)

**Mech finished ahead on all 13 one-worker inputs by elapsed time.**
Eleven optimized native results passed the output checks. The fast-math
OpenMP C program diverged at 1,000 and 10,000 bodies. All Mech N-body
outputs matched strict C bit for bit. Keep the fast and strict C results
separate. Switching C builds reuses the same Mech samples.

Mech finished ahead in **42 of 42** checked comparisons with the four
other languages we could time. On quadratic Quickhull, Mech averaged
5.723 s and SaC averaged 6.314 s.
The two hulls match on all corners and differ on points along straight
edges. The [Quickhull breakdown](#quickhull-results) separates the
compiler change from the source rewrite. Three further attempts stopped
before returning results. These M1 timings are exploratory.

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

The measurements below cover the CPU. A [separate attention study](../apple-m1-attention/README.md)
compares the same FP32 source on one CPU worker, four CPU workers and
[Metal](../apple-m1-metal/README.md).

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
* [Quickhull](quickhull-packed.json) runs on three sets of 100 million
  points. Each pair ran in both orders, once per order in fresh processes.
  A warmup preceded two timed calls per side in each process. Both builds
  of the Mech object, from source and from the decoded artifact, had to
  match. Each measured index sequence matched PBBS byte for byte. See
  [the four Mech versions](#quickhull-results) below. The current
  Quickhull revision is `6b600bfc3f`. N-body, MultiGrid and Attention
  retain their measured revision `b9f8a2cb95`.

The reported rates follow the study's nominal operation counts. For
N-body use `(19 n² + 12 n) t`, for MultiGrid use `58 t n³` and for
Attention use `N² (4 d + 5)`. These count the specified work even
when the compiler removes duplicate arithmetic.

## Quickhull results

The [previous Mech build](../apple-m1-ordered-scans/quickhull.json)
at `925ab18964` used the [framed source](../../quickhull-framed.mec).
Revision `5c080ddaec` [reran it unchanged](quickhull.json). That
compiler derived the key columns from the comparisons and avoided work
on interior rows and groups with no better candidate. It proved the
range once on contiguous scans and prefetched indirect rows. Every
actual indirect read still checks its index.

The [combined scan](../../quickhull-fused.mec) scores both child edges
while visiting each candidate. Each filter retains the original order.
The same loop tracks the best score and index for each child, keeping
the last maximum on ties. Previously one scan found the winner and two
more filtered the children. Revision `a0dc72678a` lowers those independent
updates together. All four versions expand sixteen frames and use a
dynamic stack for deeper calls. Each child list in the combined and
packed versions starts with capacity
`floor(n/2) + floor(n/8) + 4`. This is a tuning choice. Either list can
grow if more points pass its filter.

The [packed source](../../quickhull-packed.mec) uses the original unsigned
32-bit coordinates and stores one-based candidate indices in 32 bits.
The runner limits inputs to 100 million rows. Mech still returns 64-bit
indices. The runner converts these to zero-based 32-bit PBBS indices
after timing. Widening to FP64 happens inside the timed Mech call, before
subtraction. All unsigned 32-bit integers are exactly representable.
The initial pass now evaluates both directed edges and both winners
together. Each initial list reserves room for up to the input count.
The scan evaluates each orientation separately in its original order
because rounding can change when the edge reverses.

| Input | Earlier Mech | Compiler only | Combined scan | Packed scan | Gain over combined | PBBS | SaC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Circle | 1.841 | 1.168 | 0.906 | 0.558 | 1.62× | 2.065 | 1.998 |
| Rectangle | 1.286 | 0.690 | 0.671 | 0.434 | 1.55× | 1.385 | 1.655 |
| Quadratic | 22.695 | 17.609 | 8.272 | 5.723 | 1.45× | 25.545 | 6.314† |

Times are mean seconds per call. Each Mech column uses four measured
calls per input. The gain divides the [combined scan](quickhull-fused.json)
mean by the [packed scan](quickhull-packed.json) mean. The earlier column
in the chart holds the combined scan's PBBS mean fixed. SaC timings
come from separate runs. The [first controls](scan-controls.json),
[combined scan controls](fused-controls.json) and [packed scan controls](packed-controls.json)
each include 65 small hulls with ties, duplicates, lines, grids and curves,
plus 66 position arrays. They matched the earlier outputs byte for byte.

On quadratic, peak live array payload fell from 2.80 GiB to 1.27 GiB.
The separate input matrix fell from 1.49 GiB to 0.75 GiB. Across all
six process windows per program, the system recorded 0.000 GiB of
swapouts during Mech and 0.552 GiB during PBBS. These counters cover
all applications and include input loading and checks.

† The four timed Mech calls took 5.727, 5.717, 5.745 and 5.702 s.
SaC took 6.055, 6.655 and 6.233 s. Dividing the SaC mean by the
Mech mean gives a 1.103× speedup. The runs were separate and the
samples are small.
The [corner check](sac-quickhull-geometry.json) found the same ordered
corners with different intermediate points along straight edges. See
[SaC Quickhull](#other-m1-language-runs) below.

## Compiler assumptions

The review covered these CPU paths. They specialize loops and
expressions. None of these decisions depends on the benchmark name,
a hash of its source, an expected output or a table of input answers.
The standalone array compiler supports a limited set of pure programs.
Unsupported graphs may fail compilation. These are measurements of the
specified CPU paths, with no implication for arbitrary Mech programs.

* **Quickhull.** The compiler derives the arithmetic and comparison
  operators from the loop. For combined scans it checks the effects of
  every combination of up to four comparisons. Writing into unused
  array space requires a unique owner and sufficient capacity. Growth,
  shared buffers and failed guards go through the ordinary path.
  The compiler checks a whole stretch of spare capacity at a time,
  using the fact that each filter appends at most once per candidate.
  SIMD lanes evaluate independent rows. If any score can change a
  winner, the comparisons replay in source order. A checked cast to
  a smaller integer requires proof that the index fits. The fast path
  declines a row lookup computed from another changing cell.
  Independent tests include filtering offers while finding a minimum,
  reordering ranking keys and changing a tie branch to prevent fusion.
* **N-body.** The timed compiler had a hand-written inverse-distance
  pattern. It guarded equal weights and bounded coordinates. Revision
  `a2a1cb61c3` removed the formula and its hand-written arithmetic.
  It derives the sign change under exchanging rows and bounds each
  instruction for finite values, nonzero divisors and safe square roots.
  Every snapshot still checks the weights and coordinates. The ordered
  stream handles failed guards. The generated array, reduction and update
  objects matched all 18 archived objects at the three sizes and both
  worker counts. Tests also cover a linear field, a four-column cubic
  field, unequal weights and invalid domains.
* **Attention.** The array path checks the data flow through two matrix
  products with an intervening selection, transform and ordered sum.
  Full tiles can reuse a packed panel. Tail rows use a scalar schedule.
  All full input matrices are ones. Smaller nonuniform Mech, C and DaCe
  checks provide more evidence about the arithmetic. A full uniform
  input alone cannot test the response to varied scores.
* **MultiGrid.** Tiling across three periodic maps requires compatible
  buffers and a proved neighborhood for every changing input. The tile
  schedule has bounds and parity checks on the side length. It does
  not identify NAS inputs by the positions or values of their sources.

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

### Additional one-worker timings

The [runner](../../m1_additional.py) uses the same M1 and the archived
Mech means, with one CPU worker for each language. The runs were sequential
and took place at different times. Only the Quickhull repeats below
alternate the launch order for the additional language programs.
The CSV gives both directions. Divide program seconds by Mech
seconds to obtain `mech_speedup`. The inverse is `relative_to_mech`.
The dagger identifies the geometric comparison. Missing runs have no estimated time.

[Source preparation](../../prepare_additional.py) reads the pinned
CFAL commit. It writes separate build files and leaves the checkout
untouched. All full Attention tests here use FP32 matrices of ones. Those
data check the output shape and normalization but do little to test the
softmax on realistic scores. A full run must return one at every position.
The runner reconstructs the hash from this check. For MultiGrid we require
agreement with the verified NAS residual within 1e−8 relative.

* [DaCe MultiGrid](dace-mg.json) ran all three classes once each. The
  [driver](../../m1/dace_mg.py) uses the released CPU graphs and the
  sequence of residual, norm and V-cycle calls from the release. The
  CPU adapter removes the CuPy import and two GPU barriers. The timer
  covers the calls from Python, including the initial and final norm.
  Compilation, loading the six graphs, copying the input and filling
  its periodic halo precede the timer. Class C took 45.37 s. The system
  compressed 96.3 GiB of pages over the life of that process, with no
  swapouts. The Class C ratio includes the effects of memory pressure.
* [Accelerate Attention](accelerate-attention.json) runs the release's
  `Flash_custom` module. The [native LLVM driver](../../m1/Other.hs)
  forces a 256-row warmup before a single full call at each size.
  [Accelerate MultiGrid](accelerate-mg.json) uses the same driver with
  a one-cycle warmup before the full run from zero. We first ran
  [the original mirrored boundary](accelerate-mg-mirror.json). Its
  residuals differed from NAS on A and B. Changing only `mirror` to
  `wrap` implements NAS periodic boundaries and both residuals pass.
  Only the periodic runs count in the table.
* [SaC Attention](sac-attention.json) uses two fresh calls per size.
  We replaced the block-dependent Q initializer with ones to match the
  other full tests. K and V were already ones. The product and softmax
  code are unchanged. A fold counts unequal elements after the timer.
* [SaC MultiGrid](sac-mg.json) reconstructs the twenty nonzero entries
  from each hash-checked NAS input. The SaC program samples even indices
  for restriction and shifts the initial grid periodically by one cell.
  We retain this convention from `Input.sac` and time only the original
  MG call. The released `-maxwlur 27` configuration exhausted a 64 MiB
  stack during modulo partitioning. With a larger stack the compiler
  reached our 1 GiB swapout limit. The timed build keeps `-maxwlur 27`
  and adds `-maxwlmp 1`, which limits modulo partitioning. This can
  materially slow a periodic stencil. A and B each completed one cold
  call. The Class C program reached the same swapout limit during its
  first attempt and received no time or ratio. A separate
  [Class A check](sac-mg-check.json) took
  10.157 s with the same binary.
* [SaC Quickhull](sac-quickhull.json) uses the [point runner](../../m1_sac_hull.py).
  It regenerates the three 100-million-point PBBS files, checks them
  against the original hashes and uses the release's `points2sac.c`.
  Each input is read from a temporary file before a single timed call.
  The program writes every coordinate after the timer. We compare the
  full sequence of FP64 pairs against the original points at the saved
  PBBS indices. The recursive release function writes the pivot to
  `hull[lcount]`, losing its starting offset. On a square with four
  interior points, it returned four entries including two zero pairs.
  We changed that write to `hull[hull_count + lcount]`, preserving the
  search and partition code. The [uncorrected circle control](sac-quickhull-original.json)
  got the count right but failed the coordinate check, so it has no ratio.

The corrected SaC code returned the exact ordered points for circle
and rectangle. Its first circle time was 1.756 s, faster than the earlier
Mech mean of 1.841 s. We [repeated both comparisons](sac-quickhull-recheck.json)
in both launch orders using that Mech executable. Each repeat used a new
process. Mech warmed up once in each process as in the original test.
SaC read the input before the timer and used it once. Each of these two
SaC cells includes all three observed times. The repeated Mech calls
provide a check on the earlier timings and are kept separate. The
current chart uses the packed Mech loop for all three inputs.

| Input | SaC first call | SaC repeats | Mech repeats before optimization |
|---|---:|---:|---:|
| Circle | 1.756 s | 2.283, 1.954 s | 1.839, 1.824 s |
| Rectangle | 1.374 s | 1.909, 1.684 s | 1.271, 1.260 s |

The first quadratic call took 6.055 s. The [two fresh processes](sac-quickhull-quadratic-recheck.json)
using the same executable took 6.655 s and 6.233 s. The chart uses all three
times for a mean of 6.314 s. Each returned the same 548,152 vertices.
PBBS and Mech agreed on 548,157. Both the FP64 expression used to compute
orientation and the treatment of tied pivots differ between the programs.
A count mismatch alone does not imply a different geometric hull.
The [geometry checks](sac-quickhull-geometry.json) reproduced the exact
hash of the timed SaC coordinate buffer. We then removed only vertices
strictly between their two neighbors on a straight segment, using integer
cross products and dot products. Both programs retained the same 547,348
corners in the same order. The original lists included 804 and 809 extra
edge samples respectively. The dagger marks this weaker comparison.
The 41 other scored language comparisons keep their original checks.

A separate diagnostic run of the same binary took 6.619 s. That
diagnostic session overlapped compiler and test activity. For the next
check we changed the orientation expression
to use the first endpoint as the origin. This gave the same coordinate
hash as before. Also replacing the strict maximum test with an inclusive
one gave 548,080 points and the same corners. SaC partitions from both
ends in blocks and changes the order of ties. Its last maximum therefore
need not be the last in input order. These diagnostics do not enter the
timing averages. SaC still avoids indirect reads by rearranging the point
array itself. Mech keeps stable indices into immutable rows.

The new runners check for less than 4 GiB free disk space, more than
1 GiB of new system swapouts, or 600 s of process wall time. We lowered
the swapout limit to 256 MiB for the [largest Accelerate Attention
run](accelerate-attention-large.json) because the published peak was
8,239 MiB. It passed in 95.650 s with no new swapouts. The system
compressed 26.3 GiB of pages during this run. The process limits
include startup and I/O. The `compressed_gib` and `swapout_gib` columns
sum page activity across the recorded process windows, including warmup
where applicable. Empty fields mean unavailable counters. Like all other
VM deltas here they cover the whole system and may count pages repeatedly.

The released DaCe Quickhull folder contains a NumPy program. Appendix A
has no DaCe Quickhull numbers. We have no Dyalog installation for the APL
column. The published one-core Accelerate memory peaks for MultiGrid C
and the three Quickhull inputs are 14,745 and 13,001–16,958 MiB. We left
these cases out on the 8 GB M1.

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
so the programs never compete for CPU time. Use the timed Mech
revision `b9f8a2cb95` for the commands below except where indicated.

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

### Quickhull runs

Build the following examples in each Mech checkout. Here `$scans` is
the `5c080ddaec` checkout, `$combined` is `a0dc72678a` and `$packed` is
`6b600bfc3f`. The old driver is the fused qualification example at `97b4da4b4f`. Use the
`925ab18964` worker from the ordered comparison. The input directories
under `$earlier/quickhull` must contain the original `points.bin` files.

```sh
for tree in "$scans" "$combined" "$packed"
do
  (cd "$tree" && cargo build --locked --release -p mech-gpu --no-default-features \
    --features canonical-native-program --example polybench_qualification --example fused_qualification)
done
python3 hull_order_check.py --mech "$scans" --work "$work" --inputs "$earlier/quickhull" --pbbs "$earlier/quickhull/hull"
python3 scan_controls.py --old-hull "$ordered/quickhull/worker" --hull "$work/quickhull/worker" \
  --old-driver "$previous_driver" --driver "$scans/target/release/examples/fused_qualification" --output "$work/scan-controls.json"
python3 hull_order_check.py --fused --mech "$combined" --work "$work" --inputs "$earlier/quickhull" --pbbs "$earlier/quickhull/hull"
python3 scan_controls.py --check-pairs --old-hull "$work/quickhull/worker" --hull "$work/quickhull-fused/worker" \
  --old-driver "$previous_driver" --driver "$combined/target/release/examples/fused_qualification" --output "$work/fused-controls.json"
python3 hull_order_check.py --packed --mech "$packed" --work "$work" --inputs "$earlier/quickhull" --pbbs "$earlier/quickhull/hull"
python3 scan_controls.py --check-pairs --old-hull "$work/quickhull-fused/worker" --hull "$work/quickhull-packed/worker" \
  --old-driver "$previous_driver" --driver "$packed/target/release/examples/fused_qualification" --output "$work/packed-controls.json"
```

### Additional language runs

Use absolute paths for `$work`, `$mech`, `$cfal` and `$earlier`.
The [M1 setup](../../m1/README.md#build-and-run) describes the LLVM,
SaC and Accelerate versions and the local linker flags. Run this from
the experiment directory with those toolchains available. The preparation
step reads the generated NAS files in `$work/multigrid`.

```sh
build="$work/other"
grid="$work/multigrid"
python3 prepare_additional.py --cfal "$cfal" --inputs "$grid" --build "$build"
```

Use the DaCe Python environment and the exports from the preceding
section. The C++ compilation may take several minutes.

```sh
export OMP_NUM_THREADS=1 OMP_DYNAMIC=FALSE OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 DACE_CONFIG="$build/dace.conf"
python m1/dace_mg.py "$build"
python -u m1_additional.py --mech "$mech" --work "$work" --kernel dace-mg \
  --binary "$(command -v python)" --source "$build/mg_dace.py" --inputs "$grid" --cases A B C
```

For SaC set `SAC_COMPILER` to the release compiler in the strict C
configuration. The generator writes a separate source per grid, selected
by the class at run time. The original and corrected hull programs have
the same input format. Allow about 3 GB for temporary point files in
addition to the 4 GiB free-space guard.

```sh
(
  cd "$build" || exit 1
  ulimit -s 65520
  "$SAC_COMPILER" matched.sac -o flash
  for name in A B C
  do
    "$SAC_COMPILER" -D "CLASS_${name}=1" -maxwlur 27 -maxwlmp 1 "grid-$name.sac" -o "grid-$name"
  done
  "$SAC_COMPILER" hull.sac -o hull
  "$SAC_COMPILER" hull-original.sac -o hull-original
)
python3 -u m1_additional.py --mech "$mech" --work "$work" --kernel sac-attention \
  --binary "$build/flash" --source "$build/matched.sac" --samples 2 \
  --cases 16384-64 32768-64 16384-128 8192-128
python3 -u m1_additional.py --mech "$mech" --work "$work" --kernel sac-mg \
  --binary "$build/grid-A" --source "$build/grid-A.sac" --cases A B C
python3 -u m1_sac_hull.py --mech "$mech" --work "$work" --cfal "$cfal" \
  --pbbs "$earlier/quickhull" --binary "$build/hull" --source "$build/hull.sac"
python3 -u m1_sac_hull.py --mech "$mech" --work "$work" --cfal "$cfal" --original \
  --pbbs "$earlier/quickhull" --binary "$build/hull-original" --source "$build/hull-original.sac"
python3 -u m1_sac_hull.py --mech "$mech" --work "$work" --cfal "$cfal" \
  --pbbs "$earlier/quickhull" --binary "$build/hull" --source "$build/hull.sac" \
  --recheck-with "$ordered/quickhull/worker"
```

To obtain the two quadratic repeats, run the corrected SaC hull command
again with `--geometry` and the same work folder. This writes a separate
`sac-quickhull-quadratic-recheck.json`. The report compares both sets of
hashes with the first check in `sac-quickhull-geometry.json`.

For Accelerate, `$pkgdb` is the GHC package database in the populated
Cabal store. Use the [GHC setup](../../m1/README.md#accelerate-and-apl)
for this host. The example builds both variants, retaining the control
under its own name. The smaller Attention runs used the first executable.
The only change in the second build is in the separate MG module.

```sh
(
  cd "$build" || exit 1
  mv MG.hs MG-wrap.hs
  for mode in mirror wrap
  do
    cp "MG-$mode.hs" MG.hs
    ghc -O1 -threaded -rtsopts -package-db "$pkgdb" -hide-all-packages \
      -package base -package deepseq -package bytestring -package accelerate \
      -package accelerate-llvm-native Main.hs -o "accel-$mode"
  done
)
python3 -u m1_additional.py --mech "$mech" --work "$work/mirror" --kernel accelerate-mg \
  --binary "$build/accel-mirror" --source "$build/MG-mirror.hs" --inputs "$grid" --cases A B
cp "$work/mirror/accelerate-mg.json" "$work/accelerate-mg-mirror.json"
python3 -u m1_additional.py --mech "$mech" --work "$work" --kernel accelerate-attention \
  --binary "$build/accel-mirror" --source "$build/Flash_custom.hs" --cases 16384-64 16384-128 8192-128
python3 -u m1_additional.py --mech "$mech" --work "$work" --kernel accelerate-mg \
  --binary "$build/accel-wrap" --source "$build/MG.hs" --inputs "$grid" --cases A B
python3 -u m1_additional.py --mech "$mech" --work "$work/large" --kernel accelerate-attention \
  --binary "$build/accel-wrap" --source "$build/Flash_custom.hs" --cases 32768-64 --swap-limit-mib 256
cp "$work/large/accelerate-attention.json" "$work/accelerate-attention-large.json"
```
