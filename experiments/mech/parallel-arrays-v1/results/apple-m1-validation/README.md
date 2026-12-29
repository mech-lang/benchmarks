# Checking Mech against the parallel array language study

**Mech reached parity on both the four-worker CPU and Metal for all
10 eligible inputs on the Apple M1.** All 20 comparisons meet the timing
criteria of at least ten calls per implementation and relative standard
error below 3% on each side. Each workload used the same Mech source
across targets. The [N-body repeats](#n-body-repeats) complete this check.

The paper did not measure Mech. Applying our single-source rule to the
[published results](#what-the-published-numbers-support) gives **1/10**
at parity for the languages in the paper. The experiments used different
machines and controls.

Before the Metal change, nine of the ten paired means reached parity. Keeping
large Metal buffers available while smaller grids ran brought MultiGrid C
above parity. [Both rounds](metal.csv) remain available.

[All M1 results](m1.csv) · [Paired CPU and GPU results](paired.csv) · [Paper results](paper.csv) · [Alternative controls](sensitivity.csv) · [Source hashes](sources.csv) · [Counts](summary.json)

## What we measured

For each program and input we divided **baseline mean time by Mech mean
time on the same target**. Above 1× favors Mech. A value of 0.8× means
Mech took 25% longer. The last column scores the same Mech source on both
four workers and Metal by taking its lower ratio. One-worker performance
is a separate check. The paired test is our additional question.

| Workload | Input | One worker | Four workers | Metal | Lower of four and Metal |
| --- | --- | ---: | ---: | ---: | ---: |
| N-body | 1k | 1.941× † | 1.729× | 1.481× | 1.481× |
| N-body | 10k | 1.984× † | 1.820× | 1.762× | 1.762× |
| N-body | 100k | 1.954× † | 1.955× | 1.639× | 1.639× |
| MultiGrid | A | 1.039× | 1.105× | 1.092× | 1.092× |
| MultiGrid | B | 1.074× | 1.342× | 1.160× | 1.160× |
| MultiGrid | C | 1.236× | 1.371× | 1.285× | 1.285× |
| Attention | 16,384 × 64 | 1.051× | 1.046× | 1.352× | 1.046× |
| Attention | 32,768 × 64 | 1.081× | 1.055× | 1.373× | 1.055× |
| Attention | 16,384 × 128 | 1.129× | 1.092× | 1.619× | 1.092× |
| Attention | 8,192 × 128 | 1.105× | 1.065× | 1.604× | 1.065× |
| Quickhull | Circle | 4.097× | Pending | No baseline | — |
| Quickhull | Rectangle | 3.254× | Pending | No baseline | — |
| Quickhull | Quadratic | 4.618× | Pending | No baseline | — |

* † Only the one-worker N-body column is preliminary. It has one
  trajectory per side and is outside the paired score. The three
  unmeasured CPU comparisons require parallel Quickhull. The paper has
  no GPU Quickhull baseline.
* Of the 36 dataset and target combinations with baselines in the paper,
  we measured 33 locally. Mech had the lower mean time in **33/33**,
  including **30/30** that met the call count and precision criteria.
  For the paired inputs, all 20 individual 95% intervals for the ratio of
  baseline time to Mech time lie above 1. The intervals have no adjustment for
  multiple comparisons.
* Scores describe this 8 GB M1 Mac mini on AC power with four CPU workers
  and a shared-memory GPU. The paper used two 16-core AMD EPYC 7313
  processors and an NVIDIA A30. Different hardware, implementations and
  timers rule out ranking Mech against those languages from these ratios.

## What the published numbers support

Van Balen et al., [*Comparing parallel functional array languages*
(JPDC, article 105375)](https://doi.org/10.1016/j.jpdc.2026.105375),
Section 10.3 picks the fastest language **independently** for each input
and target. The 13 inputs have one-core, 32-core and GPU slots. Removing
the three missing GPU baselines leaves 36, including multicore Quickhull.
For throughput, the ratio is language GFLOP/s divided by baseline GFLOP/s.
For Quickhull it is baseline seconds divided by language seconds.

| Source | At least 100% | Above 80% including parity | At most 50% |
| --- | ---: | ---: | ---: |
| Reported in Section 10.3 | 23/36 | 28/36 | 2/36 |
| Recomputed from [Tables 5–8](../../study.csv) | 23/36 | 27/36 | 2/36 |
| Recomputed from [Appendix A](../../appendix.csv) | 21/36 | 27/36 | 2/36 |

The [PDF check](../../check_paper_tables.py) matched 196 numeric and
38 missing entries in **each** transcription. It also checked dimensions,
units, detailed statistics and Table 9 totals. Table 8 shows 25.8 GFLOP/s
for one-core APL at 8,192 × 128. Correcting the transcription from 25.9
leaves every winner unchanged.

* The two apparent ties in Table 5 are 32-core N-body. Appendix A gives
  DaCe 198.73 against 199.40 at 1k and SaC 558.51 against 559.25 at 10k.
  Both are below parity even allowing each printed mean to move by
  0.005 GFLOP/s.
* Only one best Appendix A ratio can cross 80% under that rounding
  assumption. One-core SaC on MultiGrid C gives 5.33/6.67 = 79.91%.
  Independent rounding of the two means allows 79.78% to 80.05%.
  [The bounds](paper.csv) quantify rounding only.
* Section 5.4 says the authors used raw measurements. The
  [raw archive](https://doi.org/10.5281/zenodo.20715635) was unavailable
  during this audit. The printed figures cannot establish all the
  authors' decisions at the cutoffs. We retained all published means,
  including the nine runs listed for 32-core SaC N-body at 10k.

Our paired test asks whether **one** eligible program achieves at least
80% on **both** the multicore CPU and GPU for a given input. Compute the
weaker of those two ratios for each language, then choose the largest.
Both printed tables and Appendix A give **2/10** at 80% and **1/10** at
parity. Futhark reaches 80% at 10k and 100k bodies, and parity at 100k.
Sections 5.3 and 9.7 describe distinct DaCe programs for CPU and GPU on
N-body and attention. Admitting those pairs adds both width-128 attention
inputs at 80%, for **4/10**, with parity unchanged. The [paired data](paired.csv)
identify the winning languages and compare the two eligibility rules.

The [Appendix A means](../../appendix.csv) show why the paired count
is small. Futhark reached 1.478× on the GPU at 10k bodies, but the CPU
ratio of 535.19/559.25 was 0.957×. At 100k it reached 1.026× on the CPU
and 1.182× on the GPU. On MultiGrid A, Futhark achieved 1.534× on the
GPU and 0.190× on the CPU. The [authors](https://www.sciencedirect.com/science/article/pii/S074373152600153X)
discuss CPU scheduling overhead and differences between the two
backends in Sections 6.3 and 10.4.
These observations describe the implementations tested in the paper.

## Do the workloads match?

The reference source is [CFAL-bench at a49156d](https://github.com/diku-dk/CFAL-bench/tree/a49156d464b06840331629d88385d4777203b6e0).
Each local comparison uses the same input on both sides. The control
programs and arithmetic matter as much as the shapes.

* **[N-body](../apple-m1-nbody-portability/README.md)** runs 1k, 10k and
  100k bodies for 100k, 1k and 10 steps respectively, with unit masses
  and a 0.01 time step.
  Mech reproduced all final position bytes of the strict
  [OpenMP C](https://github.com/diku-dk/CFAL-bench/blob/a49156d464b06840331629d88385d4777203b6e0/nbody-naive/baseline-cpu/nbody.c#L73-L79)
  reference with contraction disabled. Each trajectory restarted from the
  same initial state. C adds 2⁻⁵³ after the square root. The released
  [CUDA code](https://github.com/diku-dk/CFAL-bench/blob/a49156d464b06840331629d88385d4777203b6e0/nbody-naive/baseline-gpu/nbody.cu#L42)
  adds 10⁻⁹ inside it. Our handwritten Metal control follows strict C.
  Earlier fast-math C comparisons gave 1.09–1.14×, with final positions
  outside tolerance at 1k and 10k. They remain separate in
  [the sensitivity data](sensitivity.csv).
* **[MultiGrid](../apple-m1-grid-portability/README.md)** uses NAS grids
  256³ for 4 and 20 cycles, and 512³ for 20 cycles. Each NAS Fortran run
  passed its self-test. The Mech targets and handwritten Metal agreed
  bit for bit on the final FP64 RMS residual. NAS had a separate 10⁻⁸
  relative tolerance. The check covers the final scalar only.
  Mech keeps the eight-cell base case, control flow and final ordered sum
  on the host. The [Metal comparison](#multigrid-time-outside-gpu-execution)
  includes the earlier results. Both here and in N-body the Metal
  implementations share software FP64 primitives. Four CPU workers
  completed every input sooner.
* **[Attention](../apple-m1-attention-draft16/README.md)** uses FP32
  tiled C ported from AVX2 to NEON and resident Apple MPSGraph on the GPU.
  Section 9.2 describes random inputs. The pinned
  [CPU](https://github.com/diku-dk/CFAL-bench/blob/a49156d464b06840331629d88385d4777203b6e0/FlashAttention/baseline-cpu/flash_attention_cpu.c#L243-L251)
  and [CUDA](https://github.com/diku-dk/CFAL-bench/blob/a49156d464b06840331629d88385d4777203b6e0/FlashAttention/baseline-gpu/flash_attention_gpu.cu#L426-L433)
  programs default to ones without supplied arrays. The table uses those
  defaults. Mixed inputs with seed 42 also favored Mech on all 12 means.
  Both series passed the maximum absolute error limit of 2 × 10⁻⁶.
  The paper's exact random values remain unknown.
* **[Quickhull](quickhull.json)** compares the
  [48-line program](../../quickhull-recursive-filters.mec) directly with
  pinned PBBS C++ with one worker. The build matched the
  [previous object and 65 controls](../apple-m1-hull-fusion/README.md).
  On each 100-million-point cloud every timed call matched the ordered
  PBBS vertex indices byte for byte. The earlier SaC comparison used
  another comparator and is excluded here.

The [four Mech sources](sources.csv) contain **153** nonblank,
noncomment lines with declarations included. N-body accounts for 19,
MultiGrid 71, attention 15 and Quickhull 48. Table 9 gives APL 99,
Accelerate 399, Futhark 448, SaC 479, CPU baselines 2,545 and GPU
baselines 5,981. DaCe has no complete total. Mech excludes generators,
host drivers and compiler code. The different boundaries and incomplete
target coverage limit what can be inferred about development effort.

## N-body repeats

We added **126 full trajectories** to the 18 in the initial paired study,
keeping every observation. Each trajectory represents 100 billion
ordered interactions. Every final position matched the pinned strict C
output byte for byte. Each timed entry ran in a fresh process. The CPU baseline
is strict four-worker OpenMP C. The GPU baseline is handwritten Metal.
Both GPU programs use the same software FP64 primitives.

For equal masses, reversing a pair negates its contribution. Mech
derives this property from the operations in the source and checks
the masses and numeric bounds at runtime. The proof is in
`hosts/gpu/src/fused_f64/tile/pairs.rs` in the Mech checkout. This lets it
compute each interaction once for both bodies while preserving the
order of additions for each body. If the checks fail, the
[original calculation](../apple-m1-nbody-portability/README.md#arithmetic-and-schedules)
still runs. The controls compute both directions separately. The
ratios include this difference in work. GFLOP/s here describes nominal
work for the original problem, independent of the instruction count.

Mech finished sooner in **all 72 pairs**. At each size on each target,
even the slowest Mech trajectory finished sooner than the fastest control.
The time columns give mean seconds per complete trajectory. The last
column is the larger of the two relative standard errors. The ratio
divides baseline mean elapsed time by Mech mean elapsed time.

| Bodies | Target | Pairs | Mech | Baseline | Ratio | 95% interval | Max RSE |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1k | Four workers | 14 | 26.55 | 45.89 | 1.729× | 1.646–1.821× | 2.824% |
| 1k | Metal | 10 | 264.25 | 391.38 | 1.481× | 1.474–1.488× | 0.223% |
| 10k | Four workers | 18 | 22.71 | 41.34 | 1.820× | 1.732–1.920× | 2.877% |
| 10k | Metal | 10 | 220.77 | 388.98 | 1.762× | 1.761–1.762× | 0.010% |
| 100k | Four workers | 10 | 21.05 | 41.16 | 1.955× | 1.924–1.987× | 0.723% |
| 100k | Metal | 10 | 224.01 | 367.09 | 1.639× | 1.638–1.640× | 0.022% |

We alternated launch order, continuing from two CPU pairs and one GPU
pair per size. At ten pairs we checked both relative standard errors.
If either reached 3%, we kept the data and added two pairs, one in
each order, until both passed. The stopping rule uses precision alone.
The runner caps each series at 24 pairs and the report still checks
precision at the cap.

Other CPU activity was visible during the campaign, including a separate
compiler process. This may have contributed to timing variation. The
table shows each checkpoint for the CPU sizes that needed extra pairs.
The resulting intervals are descriptive because the sample size depends
on the observed variation.

| Bodies | Pairs | Mech RSE | Strict C RSE | Ratio |
| --- | ---: | ---: | ---: | ---: |
| 1k | 10 | 3.506% | 1.531% | 1.696× |
| 1k | 12 | 3.136% | 1.348% | 1.713× |
| 1k | 14 | 2.824% | 1.167% | 1.729× |
| 10k | 10 | 4.904% | 0.781% | 1.770× |
| 10k | 12 | 4.176% | 0.656% | 1.789× |
| 10k | 14 | 3.627% | 0.563% | 1.802× |
| 10k | 16 | 3.211% | 0.498% | 1.811× |
| 10k | 18 | 2.877% | 0.444% | 1.820× |

[Order and sample checks](sensitivity.csv) show the initial ratios,
the added pairs alone and each launch order separately. Every one of
these N-body comparisons favored Mech. The strict CPU baseline and the
Metal control implement the same update as Mech. The earlier fast-math
comparison has a separate numerical contract.

The [original CPU and GPU measurements](../apple-m1-nbody-portability/README.md)
and additional [CPU](nbody/cpu.json), [1k Metal](nbody/1000/gpu.json),
[10k Metal](nbody/10000/gpu.json) and [100k Metal](nbody/100000/gpu.json)
files are kept separately. In [m1.csv](m1.csv), a plus sign separates
the original checkout from the repeat checkout. The repeat checkout
was `22836e0396`. Its installed driver matched the [recompilation
record](../apple-m1-nbody-portability/recompiled.json) from `142439479b`.
The [audit](../../nbody_portability_report.py) checks input frames,
generated CPU objects, host sources, shaders, executable identities,
launch order and results against the original records. Linked Rust
worker hashes can change with the temporary build path. Each new CPU
launch records its executable hash.

## MultiGrid time outside GPU execution

The first ten-call result for Class C was 0.931×. Mech spent less time
executing GPU commands, yet its complete solve took longer. Large buffers
were still allocated while the solver visited small grids. The updated
Metal bridge (Mech revision `22836e0396`) declares retained buffers on
each transfer-mode encoder with `useResource`. It limits those
hints to the submitting thread when allocations fit the device's recommended
working set and keeps the output's writable binding. Kernel arguments,
the arithmetic and synchronization stay the same.

Each mean uses ten fresh launches per side and is in seconds.
The outside column subtracts summed command-buffer time from Mech elapsed
time. It includes host work and gaps between submissions. It cannot isolate
paging costs.

| Class | Round | Mech | Mech device | Mech outside | Handwritten | Handwritten / Mech |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| A | Before | 0.78 | 0.57 | 0.21 | 0.85 | 1.093× |
| A | After | 0.78 | 0.57 | 0.21 | 0.85 | 1.092× |
| B | Before | 3.37 | 2.80 | 0.57 | 3.94 | 1.170× |
| B | After | 3.39 | 2.80 | 0.60 | 3.94 | 1.160× |
| C | Before | 33.65 | 22.46 | 11.19 | 31.34 | 0.931× |
| C | After | 24.44 | 22.13 | 2.31 | 31.40 | 1.285× |

Class C elapsed time fell **27.4%** (1.38× speedup). Time outside GPU
execution fell by 8.88 s. The ratio of handwritten to Mech time after the
change was **1.285×** with an individual 95% interval of
1.282–1.288×. Both launch orders favored Mech. We used
Class C to tune the change. The two rounds ran at different times, so
the before-to-after change can include system effects. Each round has
its own contemporaneous handwritten comparison.

Mech's mean times on A and B rose by 0.2% and 0.8% respectively. The
peak live array payload was unchanged at 400 MiB on A and B and
3,200 MiB on C. This excludes the input, idle buffers and driver storage.
Memory pressure persisted. Across ten Mech C launches the system reported
9,782 MiB of swap-outs before and 7,612 MiB after. These counters cover
all processes and can count the same page more than once.

The [previous build](../apple-m1-grid-portability/build.json) and
[updated build](metal/build.json) have the same compiler driver, array
source, emitted objects, arithmetic library, host source, handwritten
binary and shader hashes. All [48 controls](metal/controls.json) and
every full solve preserved the exact expected residuals. The first
allocator and the first two tuned launches remain in
[the sensitivity data](sensitivity.csv).

## Timing and uncertainty

* We used complete elapsed calls including host work and synchronization.
  Compilation, external input and output transport, and result comparisons
  are outside the timers. [Compiler revisions](m1.csv) vary across
  campaigns. The archive checks source and binary identities against
  the original workload reports.
* Section 5.4 describes up to five warmups and at least ten runs with a
  standard error under 3%. Our screen requires at least ten timed calls on **each**
  side and relative standard error below 3% for **both**. We divide the
  sample standard deviation by the square root of the call count and
  by the arithmetic mean. Passing that screen alone cannot establish a
  speed advantage.
* MultiGrid uses ten fresh launches on each side, balanced across both
  orders. The serial series retains an older Mech worker in its launch
  order, excluded from the ratio. N-body and MultiGrid do not require
  a full extra warmup solve per process. Quickhull has two launches per
  side with one warmup and five timed calls each. Attention has three
  timed calls per CPU launch after a warmup and 30 GPU submissions after
  four warmups.
* [The detailed file](m1.csv) also groups CPU calls by process and treats
  each attention GPU submission as one observation. Requiring ten of
  these observations per side covers seven paired inputs, including all
  N-body and MultiGrid inputs and 32,768 × 64 attention. All seven
  reached parity. The other three attention CPU comparisons have eight
  independent launch pairs and 24 timed calls per side.
* When there are at least four pairs the file gives individual 95% Fieller
  intervals for the ratio of means using the [paired method](../../attention_portability.py).
  The one-worker 16,384 × 64 uniform attention interval includes parity.
  Shared warmups, successive launches and memory pressure
  can correlate observations. These intervals assume independent pairs
  and have no adjustment for testing multiple inputs.
* Rates use nominal work divided by mean time, with work counts
  (19n² + 12n)t, 58tn³ and n²(4d + 5) for N-body, MultiGrid and attention.
  Quickhull uses seconds. Averaging per-call rates instead gives the same
  threshold counts. The ratios use full precision before display rounding.

## Recheck the archive

Run from [the experiment directory](../../) with Python 3.10 or newer.
The default audit reads the archived data, checks correctness records,
recomputes results and fails on a changed CSV or JSON summary.

```sh
python3 paper_validation.py
python3 -m unittest discover -q
python3 check_paper_tables.py "$pdf"
```

The last command uses Poppler's `pdftotext -layout` with the
[final journal PDF](https://www.research-collection.ethz.ch/server/api/core/bitstreams/a90797da-f8f9-41fa-9754-574b476be1cb/content).
Use `python3 paper_validation.py --write` to rebuild only the derived
CSVs and summary. The PDF and compiled binaries stay outside the repository.

To repeat N-body on the original machine, use the [original setup](../apple-m1-nbody-portability/README.md#reproduction),
including the pinned strict C executable and the driver from the
[recompilation record](../apple-m1-nbody-portability/recompiled.json).
Use a fresh scratch directory and run the two targets sequentially.
Repeating a command resumes matching checkpoints.

```sh
report=$(mktemp -d)
cp -R results/apple-m1-validation/metal results/apple-m1-validation/*.json "$report/"
repeat="$report/nbody"
python3 nbody_portability.py gpu --mech "$mech" --work "$repeat" --complete-ten
python3 nbody_portability.py cpu --mech "$mech" --native "$native" --work "$repeat" --complete-ten
python3 paper_validation.py --folder "$report" --write
cat "$report/paired.csv"
```

For Quickhull and MultiGrid on the original machine, use the
[PBBS executable and generator](../apple-m1-baselines/README.md),
[prepared final grid directory](../apple-m1-grid-portability/README.md)
and a copy of the [serial grid archive](../apple-m1-grid-layout/README.md)
with its matching executables. Keep the original measurements intact.

```sh
python3 validation_hull.py --mech "$mech" --native "$pbbs" --work "$out"
python3 grid_portability.py --mech "$mech" --work "$grid" --native "$nas" --complete-ten
python3 grid_repeat.py "$serial" --previous "$previous" --current "$current" \
  --nas "$nas" --add-pairs 0 0 2
```

[The reader](../../validation_samples.py) combines the archived runs with
[extra CPU](extra-cpu.json) and [extra GPU](extra-gpu.json) launches. For
[the serial extension](extra-serial.json) it takes only the 12 new Class C
records after the 18 original launches, four for each program in the
three-way comparison.

The first round is stored alongside this report. The updated
[initial pairs](metal/gpu.json) and [additional pairs](metal/extra-gpu.json)
supply all three current Metal ratios. The two rounds are never pooled.

Use Mech revision `22836e0396` and a fresh directory for the second
round. The preparation step recompiles the original and decoded objects
and checks all controls. The repeat step runs both Metal implementations
in both orders.

```sh
python3 grid_portability.py --mech "$mech" --work "$newgrid" --native "$nas" --prepare-only
python3 grid_portability.py --mech "$mech" --work "$newgrid" --native "$nas" --repeat-metal
```
