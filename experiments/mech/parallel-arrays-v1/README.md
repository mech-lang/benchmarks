# Parallel functional arrays in Mech

Can one Mech program run efficiently on a multicore CPU and a GPU while
preserving its numerical and reactive semantics? This experiment checks each
numerical program on the CPU and tests whether the compute backend can lower
it. We use the published measurements to calculate how often the same
implementation cleared a performance threshold on both machines.

## Combined M1 results and paper validation

The [validation report](results/apple-m1-validation/README.md) compares
the same Mech sources with local baselines on **33 of the paper's 36
dataset and target combinations**. The [M1 measurements](results/apple-m1-validation/m1.csv)
include the 48-line Quickhull program against PBBS and ten calls per
implementation for every MultiGrid comparison. [Paired scores](results/apple-m1-validation/paired.csv)
use the lower of the four-worker and Metal ratios. All ten inputs reached
parity on both targets by mean time. Each of the 20 comparisons has
at least ten calls per implementation and relative standard errors
below 3% on both sides. The single-worker column is a separate check.

Declaring retained buffers to Metal [reduced Class C time](results/apple-m1-validation/README.md#multigrid-time-outside-gpu-execution)
from **33.65 s to 24.44 s**. Handwritten Metal averaged **31.40 s** in
the new round. The array source, emitted kernels, peak array storage and
final residual were unchanged.

The [published measurements](results/apple-m1-validation/paper.csv) stay
on their own EPYC and A30 hardware. Run `python3 paper_validation.py`
to check the local results and the calculations using both printed tables
and Appendix A. The individual reports below retain their earlier runs.

## Short FP32 device comparison

In [six single-run comparisons](results/apple-m1-fp32/README.md), Metal
finished 1.49–2.72× faster for N-body and 7.95–9.26× faster for MultiGrid
than four M1 CPU workers. Every FP32 output matched across devices. The
longest N-body trajectory diverged from FP64, and the grid residuals
exceeded the FP64 tolerance. The parity scores above remain separate.

## Original MultiGrid comparison on the M1 CPU and GPU

The [same 71 lines](multigrid-typed.mec) ran on one CPU worker, four CPU
workers and Metal. In the [paired M1 comparison](results/apple-m1-grid-portability/README.md),
four-worker NAS Fortran took **1.086×, 1.346× and 1.406×** as long as
four-worker Mech on A, B and C. Handwritten Metal took **1.094×, 1.165×
and 0.928×** as long as Mech on the GPU. All three classes reached
80% of both local baselines. On C, keeping large shared buffers available
cut the mean Mech GPU time from 74.56 s to 33.93 s. Handwritten Metal
took 31.48 s. Four CPU workers finished each class sooner than either
software FP64 GPU implementation. All three Mech targets and handwritten
Metal returned bit-identical FP64 residuals.

## N-body on the M1 CPU and GPU

The [19-line program](nbody-openmp.mec) ran unchanged on one CPU worker,
four CPU workers and Metal. Every final position matched strict C
byte for byte. In the [full M1 repeats](results/apple-m1-validation/README.md#n-body-repeats),
four-worker strict OpenMP C took **1.729–1.955×** as long as Mech on
four workers. Handwritten Metal took **1.481–1.762×** as long on the GPU.
Both Metal paths used the same software FP64 primitives. Four CPU
workers were faster in absolute time. The [initial report](results/apple-m1-nbody-portability/README.md)
retains its original sample counts.

## Attention on the M1 CPU and GPU

The [Draft 16 comparison](results/apple-m1-attention-draft16/README.md)
runs the [same FP32 program](attention-f32.mec) with one CPU worker, four
CPU workers and the M1 GPU. It compares tiled C at each worker count and
Apple MPSGraph on the GPU. Timings include checking that the input values
satisfy the compiler's bounds. The report includes mixed inputs, launch
order, uncertainty intervals and a comparison against checking each score.

The [earlier three-target study](results/apple-m1-attention/README.md)
and its [Metal results](results/apple-m1-metal/README.md) retain their
original compiler revisions and raw measurements.

## Latest single-worker comparison on the M1

The [48-line recursive Quickhull program](quickhull-recursive-filters.mec)
beat [SaC in both launch orders](results/apple-m1-hull-fusion/README.md)
on each 100-million-point input. SaC time divided by Mech time on first
calls was **3.731× for circle, 3.834× for rectangle and 1.168× for quadratic**.
Mech matched all ordered PBBS indices. SaC agreed on every corner and
returned five fewer points along straight edges on quadratic. The new
compiler combines stable filters with ordered extrema. The shorter program
reserves more live array storage than the 84-line program below.

[Recursive Quickhull](results/apple-m1-hull-recursive/README.md)
ran the [packed program](quickhull-recursive-packed.mec) directly, removing
the 16 generated traversal levels. PBBS C++ time divided by Mech time was
**1.888× for circle, 1.566× for rectangle and 3.049× for quadratic**.
Both launch orders favored Mech on all three 100-million-point inputs.
All ordered vertex indices matched. The [13-input matrix](results/apple-m1-hull-recursive/ratios.csv)
updates the three Quickhull rows and retains the other ten measurements.
[Recompilation](results/apple-m1-hull-recursive/objects.json) reproduced the
machine code for all 13 inputs.

The [MultiGrid comparison](results/apple-m1-grid-layout/README.md) uses
the [same typed MultiGrid program](multigrid-typed.mec) on two Mech
compiler revisions. Across [paired runs](results/apple-m1-grid-layout/README.md#paired-runs),
NAS Fortran time divided by Mech time was **1.039× on A, 1.074× on B and 1.207× on C**.
Values above one favor Mech. The [initial pass](results/apple-m1-grid-layout/README.md#full-single-worker-comparison)
gave 1.016×, 0.845× and 1.252× respectively. Combining that pass with
every paired launch gives [1.037×, 1.048× and 1.214×](results/apple-m1-grid-layout/paired.csv).

All MultiGrid residuals kept their original FP64 bits. The compiler now
separates the scratch planes and shares column offsets. This preserved
the 23% reduction in peak array storage from the [earlier streaming
compiler](results/apple-m1-grid-stream/README.md).

The [previous comparison](results/apple-m1-grid-states/README.md) measured
the benefit of carrying checked array bounds across state transitions.
The [first bound comparison](results/apple-m1-grid-bounds/README.md)
measured reuse within a single logical array view.
The [source comparison](results/apple-m1-grid-record/README.md)
separates the effects of the compiler, the structural coefficient
record and moving the last addition into the correction pass.

## Draft 16 across all 13 CPU inputs

The [single-worker repeat and memory comparison](results/apple-m1-full-draft16/README.md)
uses strict C for N-body and checks each full-size result. Mech finished
sooner on N-body, Attention and Quickhull. NAS Fortran finished sooner on
MultiGrid. The [revised Mech program](multigrid-compact.mec) carries the
finest residual separately. The compiler can reuse an exclusive grid after
proving its last use and checking an arithmetic bound. Together they reduced
Class A and B peak live arrays from 672 MiB to 408 MiB. Class C dropped
from 5.19 GiB to 3.19 GiB and ran 6.00× faster in a single repeat with
much less swapping. These peaks exclude input storage. The FP64 residuals
were bit-identical on all three classes.

The [Metal grid checks](results/apple-m1-full-draft16/grid-controls.json)
cover both sources through Class A with CPU control flow. The
[FP64 stream checks](results/apple-m1-full-draft16/metal-streams.json)
cover both N-body formulations on smaller inputs. These check numerical
agreement. The newer comparisons above time the full inputs for
MultiGrid, N-body and Attention on all three targets.

## Earlier comparison with handwritten MultiGrid

[Full chart](results/apple-m1-full/comparison.md) · [Interactive version](results/apple-m1-full/index.html) · [Measurements and method](results/apple-m1-full/README.md)

In this earlier run Mech finished sooner than the optimized native programs on **13 of 13**
full single-worker inputs on Apple M1. **11 of 13** passed the optimized
output check. Fast OpenMP C diverged on the two longer N-body trajectories.
All three Mech simulations matched strict C bit for bit. These timings
are exploratory. In this chart **1.38× means Mech was 38% faster**.
MultiGrid C drops to 1.03× when we hold the earlier NAS time fixed.

The [packed Quickhull scan](results/apple-m1-full/README.md#quickhull-results)
cut the mean time for 100 million quadratic points from 8.27 s to
5.72 s. Every index matched PBBS in order. Peak live array payload
fell from 2.80 GiB to 1.27 GiB, excluding input storage.
See [compiler assumptions](results/apple-m1-full/README.md#compiler-assumptions)
for the limits of these CPU optimizations.

Mech finished ahead on 42 of 42 [checked comparisons](results/apple-m1-full/README.md#other-m1-language-runs)
with Accelerate, DaCe, Futhark and SaC. Signed-mass N-body uses four
workers and the other tests use one. Three attempts stopped under
memory pressure. On quadratic Quickhull, Mech was 1.10× as fast as
SaC, which averaged 6.314 s. Both programs returned the same 547,348
corners. SaC kept 804 other points on straight edges and Mech kept 809.

The paper section covers all 39 configurations on EPYC and A30, including
36 native baselines and the three Quickhull GPU inputs without baselines.
Mech remains unmeasured on those machines.

## What ran on the Apple M1

The [original optimized CPU comparison](results/apple-m1-baselines/comparison.md)
times **all 13 full inputs** with the authors’ C, Fortran and C++ programs
and Mech. The [method](results/apple-m1-baselines/README.md) covers the
NEON port of the Attention kernel, the two divergent fast-math trajectories
and the additional ordered N-body build. Mech is **1.000×** on each row.

A [MultiGrid compiler follow-up](results/apple-m1-multigrid/README.md)
reran the same Mech program on the three NAS inputs. Checked SIMD loops
and reuse of large temporary arrays sped up Mech by **7.11–7.52×**.
NAS Fortran remained **1.89–2.62×** as fast as Mech. All three final
residuals matched the previous Mech results exactly. The 13-input report
keeps the measurements from the earlier compiler.

In the [next MultiGrid run](results/apple-m1-periodic/README.md), the
compiler recognized periodic array accesses and fused three elementwise
updates. Mech sped up by another **1.38–1.46×**. NAS was **1.30×,
1.39× and 1.81×** as fast as Mech on A, B and C respectively. Peak
live numeric payload on Class C fell from 3 to 2.5 GiB.

[Reusing partial sums across planes](results/apple-m1-partial-sums/README.md)
gave another **1.10–1.11×** speedup with bit-identical Mech residuals.
Running the old compiler, new compiler and NAS in all six orders on A
and B confirmed the improvement. NAS remained **1.18× and 1.26×** as
fast on those two grids. The two-call Class C comparison put NAS at
**1.69×**.

[Input block and row reuse](results/apple-m1-row-reuse/README.md)
reduced Class C from **27.34 to 17.99 seconds** in the standard two-call
comparison. With fresh processes and balanced run orders, Mech took
**1.10×, 1.14× and 1.17×** the NAS time on A, B and C. The three final
Mech residuals matched the previous compiler bit for bit.

[Tiling dependent maps and pairing expansion outputs](results/apple-m1-tiled-maps/README.md)
brought Mech to **1.02×, 1.04× and 0.98×** the NAS time on A, B and C
in the balanced comparison. All three Mech residuals and 48 additional
control results matched the previous compiler bit for bit.

[Reusing adjacent array reads](results/apple-m1-overlapping-reads/README.md)
put Mech at **0.98×, 1.01× and 0.94×** the NAS time on A, B and C
in the balanced comparison. All three Mech residuals and 48 additional
control results matched the previous compiler bit for bit.

[Fusing adjacent expansions](results/apple-m1-fused-expansions/README.md)
put Mech at **0.97×, 0.99× and 0.88×** the NAS time on A, B and C
when both compiler versions and NAS ran in all six orders. Memory
compression varied across C runs. Across 30 comparisons on B,
Mech's median time was **0.990×** the NAS median. All three residuals
and 48 additional cases matched the previous compiler bit for bit.

[Keeping FP32 rows packed between products](results/apple-m1-packed-rows/README.md)
brought Mech to **0.937×, 0.919×, 0.883× and 0.906×** the tiled C time
on the four Attention inputs in study order. With mixed inputs at the same
sizes, Mech took **0.888–0.936×** the C time. Both Mech builds
returned identical bits for every output. The comparison rotates the
two Mech executables and C through each starting position.

[Quickhull and N-body with ordered scans](results/apple-m1-ordered-scans/README.md)
brought Quickhull to **0.784×, 0.850× and 0.873×** the PBBS C++ time
on circle, rectangle and quadratic. Each ordered hull matched exactly.
N-body took **0.880×, 0.913× and 0.898×** the fast OpenMP C time at
1,000, 10,000 and 100,000 bodies. The two longer fast-math trajectories
still diverged. At every size, the new Mech positions matched both
the earlier compiler and strict C byte for byte. Both workloads also
beat the corresponding controls with the earlier C and C++ times held fixed.

### Earlier Futhark comparison

The earlier study validated CPU timings for **9 of 13** with Mech and
Futhark. Mech was faster on seven of those nine. The [raw records](results/apple-m1-qualification/README.md) give sample counts,
validation and the limits that stopped the other four.

| Workload | Full inputs timed | Workers per program | Local results with Mech at 1.000× |
|---|---:|---:|---|
| N-body | 3/3 | 4 | Futhark 0.710–0.804×. SaC, Accelerate and DaCe also ran all three. |
| FP32 Attention | 4/4 | 1 | Futhark 0.060–0.096× on the uniform study inputs. |
| MultiGrid | 2/3 | 1 | Futhark 4.618–4.624× on classes A and B. Class C exceeded the original driver limits. |
| Quickhull | 0/3 | — | The 100-million-point inputs exceeded the checked output limit. We timed smaller controls. |

The [published baseline columns](appendix.csv) come from the study’s
EPYC and A30. Futhark is one of the languages under study. Its C and
multicore backends supply the reference for the table above. The separate
M1 baseline run uses the authors’ own initial conditions for N-body and
MultiGrid. Compare each ratio within its own experiment.
The separate M1 GPU results cover Attention, N-body and MultiGrid.
Mech remains unscored on EPYC and A30.

The [paper](https://doi.org/10.1016/j.jpdc.2026.105375) argues that
compilers can turn concise, architecture-independent array programs into
code competitive with hand-tuned implementations. The authors report
that at least one language matched or beat the baseline in 23 of 36
comparisons. The winner could change between targets. Our
[paired test](#paired-cpu-and-gpu-coverage) asks how often one source
program reaches at least 80% of both baselines.

## Results and sources

* [Hand-optimized CPU baselines](results/apple-m1-baselines/comparison.md) give local times, ratios, validation and a [CSV](results/apple-m1-baselines/comparison.csv).
* [Local N-body language scores](results/apple-m1-qualification/nbody-m1.md) use only Apple M1 measurements. Mech is 1.000× in every comparison.
* [Local CPU results](results/apple-m1-qualification/mech.md) cover
  full N-body, FP32 Attention and MultiGrid CPU runs and smaller cases
  for all four algorithms. Higher is faster.
* [All five published languages](results/apple-m1-qualification/published-relative.md)
  list the paper’s throughput and time measurements in their original units.
* [CPU and GPU coverage](results/apple-m1-qualification/scorecard.md) uses the
  study's separate optimized baselines. Mech has no matched A30 measurement.
* [Run notes and commands](results/apple-m1-qualification/README.md) document
  the generated and manual schedules, checked calls, compact native objects,
  full input attempts and validation failures.

The comparison comes from van Balen et al.,
[Comparing parallel functional array languages](https://doi.org/10.1016/j.jpdc.2026.105375).
We use the [CFAL-bench release](https://github.com/diku-dk/CFAL-bench/tree/v2026-06-16)
at `a49156d464b06840331629d88385d4777203b6e0`. The authors archived the
[programs](https://doi.org/10.5281/zenodo.20715489) and
[measurements](https://doi.org/10.5281/zenodo.20715635) separately.
The Mech sources here are new implementations. The benchmark runner supplies
inputs, collects outputs and checks them independently.

The [first Apple M1 run](results/apple-m1-2026-12-26/README.md) records
14 matched resident and native outputs, a timed N-body pilot and the
compute-work rejections on the three full N-body datasets.

## Run the optimized CPU programs

Use [baseline_cpu.py](baseline_cpu.py) for the authors’ CPU baselines
and matched Mech programs. The [reproduction instructions](results/apple-m1-baselines/README.md#reproduction)
cover both compiler drivers and the pinned CFAL release.

Use [optimized.py](optimized.py) for Mech and Futhark. Mech is 1.000× throughout the [M1 report](results/apple-m1-qualification/mech.md).
The local Futhark score is Mech seconds divided by Futhark seconds on
the same problem and worker count.

| Workload | Mech compiler path | Scope |
|---|---|---|
| N-body | [Original recurrence](nbody.mec) compiled to streamed destination SIMD and a fused update | One- and four-worker controls and three full four-worker sizes |
| MultiGrid | [Periodic stencils with separable grid transfers](multigrid-periodic.mec) using the compact PolyBench compiler | Small asymmetric grids and full classes A and B |
| Quickhull | [Partition before pushing](quickhull-partition.mec) using the compact compiler | Exact hull indices on three distributions and geometric edge cases |
| Attention | [Original FP32 comprehension](attention-f32.mec) compiled to packed products and row loops | Mixed inputs, nonuniform 1,024 × 64 control and four full sizes |

From the directory containing the two worktrees and the pinned CFAL checkout,
use a fresh results directory.

```sh
mech="$PWD/mech"
cfal="$PWD/CFAL-bench"
out="$(mktemp -d)"
(cd "$mech" && cargo build --locked --release -p mech-gpu --no-default-features \
  --features canonical-native-program --example polybench_qualification --example fused_qualification)
cd benchmarks/experiments/mech/parallel-arrays-v1
python3 optimized.py --mech "$mech" --cfal "$cfal" --output "$out"
```

Add `--full` to run the full inputs listed above after the controls.
The [run notes](results/apple-m1-qualification/README.md) describe the
memory limits on the remaining inputs, the original checked paths and
the compiler schedules. [Other N-body implementations](m1/README.md)
have separate build dependencies.

### What the compiler schedules

The [array harness](array_cpu.py) supplies the source, input matrix extents
and worker count. The compiler resolves the typed graph, chooses the
schedule and emits all loops, packing, kernel calls and writes in Cranelift.
The same host for both programs handles I/O, allocation, timing and a CPU
worker team. The timer includes allocation, dispatch, layout changes,
synchronization and publication of the result into its output buffer.
Compilation and linking have separate timings. This is experimental CPU
AOT execution with one final result. The resident and GPU paths are separate.

| Active program | Mech SLOC | Handwritten schedule SLOC |
|---|---:|---:|
| N-body | 19 | 0 |
| MultiGrid periodic | 76 | 0 |
| Quickhull partition | 58 | 0 |
| Attention FP32 | 15 | 0 |
| Total | 168 | 0 |

The old N-body and Attention paths used 26 lines of Mech and 148 lines
of workload-specific Rust between them. Their 34 lines of original Mech
now supply both algorithms. All seven full results matched the previous
outputs exactly. Across all four programs the application code fell
from 308 to 168 lines (45.5%). MultiGrid and Quickhull still use explicit
Mech rewrites, adding 24 lines over the 144-line original set.
Counts exclude comments, blank lines,
compiler code and the shared runner. Historical tile inputs live with
the [M1 evidence](results/apple-m1-qualification/legacy-kernels).
The source-axis and symmetric alternatives remain separate controls.

## Reproduce the checks

Use sibling checkouts named `mech` and `benchmarks` on
`codex/parallel-array-languages`. The compiler branch starts at
`a000f9ebf9`, immediately before Draft 16. Use the Rust toolchain pinned
in that checkout and Python 3.10 or later. The small controls require only
the Python standard library.

From the directory containing both checkouts, run

```sh
(cd mech && cargo build --locked --release -p mech-gpu --no-default-features \
  --features canonical-native-program --example polybench_qualification)
driver="$PWD/mech/target/release/examples/polybench_qualification"
cd benchmarks/experiments/mech/parallel-arrays-v1
python3 -m unittest -v
python3 portability.py
python3 run.py --driver "$driver" --resident --output /tmp/arrays-resident.json
python3 run.py --driver "$driver" --samples 10 --output /tmp/arrays-native.json
```

The four primary files run unchanged on both paths. The default sample count
is zero, which still runs the native program once. A failed check, unsupported
lowering, timeout or resource rejection makes the runner return nonzero.
Inspect each row in the JSON report. Failed rows carry a diagnostic and
supply no timing samples. The default timeout is 120 seconds per Mech
process. Use `--timeout` to change it.

### Compare with the archived implementations

For an independent check, install Futhark and a C compiler. From this
directory, use a clean checkout of the pinned release, including its
vendored libraries. The helper checks each primary Futhark file's SHA-256
before compiling it. Set `cfal` to the checkout path if it already exists.

```sh
cfal=/tmp/CFAL-bench
git clone --depth 1 --branch v2026-06-16 https://github.com/diku-dk/CFAL-bench.git "$cfal"
python3 upstream.py "$cfal"
python3 run.py --driver "$driver" --scale 1000 3 --cfal "$cfal" \
  --samples 10 --output /tmp/nbody-1000x3.json
```

The cross-check covers 13 of the 14 small cases. The archived hull
keeps an interior point on the all-collinear input. That case checks
Mech's explicit endpoint convention separately. The archived attention
entry requires 64 columns and groups of 1,024 keys. The adapter embeds the
small problem in that shape, masks additional keys with scores of −10,000
and compares only the original rows and columns. This is a correctness
check only.

### Compare alternative source formulations

```sh
python3 run.py --driver "$driver" --kernel nbody-symmetric --samples 10
python3 run.py --driver "$driver" --kernel attention-f32 --resident
python3 run.py --driver "$driver" --kernel quickhull-recursive --resident
```

These are separate programs. They never substitute for a failed primary
program. The runner records the source hash, input hash, output hash,
element type, resolved shape and largest absolute error on successful runs.

## Numerical contracts

| Program | What it computes | Independent check |
| --- | --- | --- |
| [N-body](nbody.mec) | Each destination reduces over all sources in FP64. A step reads a single snapshot of position and velocity. | Python visits each unordered pair once. The optional Futhark check uses the release generators and main entry. |
| [MultiGrid](multigrid.mec) | FP64 periodic 3D V-cycles. A stack preserves finer residuals down to side two. The output is the root mean square residual. | The archived `mgSAC` entry on asymmetric inputs of side four and eight, with both smoother choices. |
| [Online attention](attention.mec) | Unscaled softmax of Q times K transposed, multiplied by V. A key at a time updates the running maximum, denominator and weighted output in FP64. | Stable dense Python softmax, including a large change in maximum, and the archived FP32 `main64` entry. |
| [Quickhull](quickhull.mec) | An explicit stack splits each directed edge at its farthest candidate. It emits one-based point indices clockwise from the lexicographic minimum. | Fixed hulls for a square, a line and an irregular split. The two noncollinear hulls also agree with the archived coordinates. |

**N-body.** The [Futhark program](https://github.com/diku-dk/CFAL-bench/blob/v2026-06-16/nbody-naive/futhark/nbody.fut)
uses zero initial velocity, signed masses, a step of 0.1 and
`1 / sqrt(dot(r, r) + 1e-9)` cubed. The position update uses the incoming
velocity. One step must leave positions unchanged. The second step exposes
the force. The [archived C CPU program](https://github.com/diku-dk/CFAL-bench/blob/v2026-06-16/nbody-naive/baseline-cpu/nbody.c)
uses different inputs, softening, step size and velocity ordering.
[nbody-openmp.mec](nbody-openmp.mec) follows that C contract for the
optimized baseline run. The language comparisons use the Futhark contract. The [symmetric variant](nbody-symmetric.mec)
stores one displacement and inverse-distance cube per unordered pair and
gathers signed contributions. Its storage grows quadratically. The primary
source has no global pair table. Actual allocation and fusion remain
compiler questions.

**Attention.** The separate [FP32 program](attention-f32.mec) computes one
query at a time. Its small controls pass on both CPU paths. The primary online
version tests the rescaling identity on both CPU paths. The [Metal run](results/apple-m1-metal/README.md)
uses tiled products and shared GPU storage for the FP32 source.

**Quickhull.** The [recursive program](quickhull-recursive.mec) expresses the
two recursive branches directly. Its FP64 inputs and lexicographic pivot
rule serve the small checks. The [packed recursive program](quickhull-recursive-packed.mec)
uses u32 coordinates and selects the last maximum on ties for the PBBS
runs. The compact CPU backend passes arrays through checked non-tail
calls with a limit of 24 nested calls. The explicit stack and expanded
sources remain available to reproduce the earlier measurements.

The runner checks every returned cell. Hull indices and zero- or one-step
N-body positions require exact equality. Other FP64 results use absolute
and relative tolerances of 1e−12. FP32 uses 2e−6. Any nonfinite value fails.
These thresholds govern these checks only. Deterministic warm calls test
repeatability within an executable. Cross-device reproducibility would
require specifying the reduction tree and floating-point operations.

## Timing and scope

* `verified-warm` measures checked calls to the Cranelift CPU program.
  The driver compiles once and performs one untimed call. It checks the
  final output of every subsequent call outside the timer. Each call starts
  from the same inputs. The driver reports catalog, frontend and native
  compilation times separately.
* With `--cfal` and `--samples`, the runner also saves the archived
  sequential Futhark C entry times from `-r` and `-t`, converted from
  microseconds to seconds. Futhark warms up once and returns the last
  output. The reference runs after a successful Mech call, outside its
  timing interval. This local reference differs from the published
  optimized OpenMP and CUDA baselines.
* `resident-check` activates one instance and publishes one untimed turn
  with the driver's explicit compute and comparison allowances. A loop of
  simulation steps inside this turn has **one** publication boundary.
* On macOS the runner records peak RSS in bytes for the whole driver
  process, including the compiler, input JSON and validation. On other
  platforms this field is null. Reported work and transport counters are
  runtime accounting units. The N-body rate uses the paper's nominal
  `(19 N² + 12 N) × steps` operation count divided by the mean call time.
* Physical source lines omit blank lines and Mech line comments. They
  cover the submitted file including declarations. The paper and the
  main explorer have their own source counting policies.

### Full N-body inputs

Each call requests 100 billion ordered interactions. The options below
probe the checked driver. See the [SIMD runs](results/apple-m1-qualification/README.md)
for the standalone compiler. Here the reference simulation runs only if Mech returns a
candidate. A short run must never stand in for a full dataset.

| Option | Bodies | Steps |
| --- | ---: | ---: |
| `--study-nbody 1k` | 1,000 | 100,000 |
| `--study-nbody 10k` | 10,000 | 1,000 |
| `--study-nbody 100k` | 100,000 | 10 |

```sh
python3 run.py --driver "$driver" --cfal "$cfal" --study-nbody 1k --output /tmp/cfal-1k.json
```

## Paired CPU and GPU coverage

The [Mech measurements on the M1](results/apple-m1-validation/paired.csv)
reach parity on **10/10** inputs. The table below applies the same
criterion to **languages measured in the paper** on EPYC and A30.

[study.csv](study.csv) transcribes Tables 5–8. [appendix.csv](appendix.csv)
holds the more precise means from Appendix A. Both preserve missing cells.
The columns `1c`, `cpu` and `gpu` refer to one CPU core, 32 CPU cores and the
GPU. [portability.py](portability.py) scores each language **within a
dataset** by its weaker target on 32 cores and the GPU. For
throughput it divides the implementation rate by the baseline rate. For
time it divides baseline time by implementation time. A dataset qualifies
if any one eligible implementation clears the threshold on both targets.

| Eligibility | At least 80% | At least 100% | Above 100% |
| --- | ---: | ---: | ---: |
| Single source | 2/10 | 1/10 | 1/10 |
| Separate target programs permitted | 4/10 | 1/10 | 1/10 |

Futhark qualifies on N-body at 10,000 and 100,000 bodies. Allowing
DaCe's separate CPU and GPU programs adds the two width-128 attention
datasets. Quickhull has no GPU baseline and stays outside the denominator.
Both sets of printed figures give the same paired results. These figures
do not score Mech.

The paper's separate per-target analysis allows the winning language to
change for each of 36 instances. It includes single-core CPU results.
Strict threshold comparisons on the printed numbers give the following
counts.

| Source | At least 100% | Above 80% | At most 50% |
| --- | ---: | ---: | ---: |
| Reported in Section 10.3 | 23 | 28 | 2 |
| Tables 5–8 | 23 | 27 | 2 |
| Appendix A means | 21 | 27 | 2 |

For example, two apparent 32-core N-body ties in Table 5 resolve to
198.73 versus 199.40 and 558.51 versus 559.25 GFLOP/s in Appendix A.
The single-core SaC MultiGrid C ratio is 5.33/6.67, about 79.91%.
Section 5.4 says the authors used raw measurements. The printed numbers
alone cannot resolve the discrepancy. Keep the reported counts distinct
from recalculations.

## What would establish portability

1. Repeat the separate one-worker N-body checks against strict C using
   the same [numerical contract](results/apple-m1-nbody-portability/README.md)
   and precision criteria. Measure parallel Quickhull against multicore PBBS.
2. Qualify [the same sources](results/apple-m1-validation/sources.csv)
   and matched controls on the study's hardware. Keep compilation,
   transfers, peak storage, input generation and all failures visible.
   Compare against unrounded study measurements when available.
3. Compare resident execution against a retained implementation with
   equivalent observations. Vary the input cadence and invalidation scope,
   expose intermediate states, then inject a failed turn. Check rollback
   and recovery before timing publication or CPU/GPU coordination.
