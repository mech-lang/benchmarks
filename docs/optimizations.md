# Mech optimization history

These studies document how Mech improved during the Benchmarks Game evaluation: the idea, the general language/compiler/runtime change, its measured effect, and the evidence. The [structured ledger](optimization-history.json) records exact medians and stable study IDs for later summaries. Raw historical reports remain authoritative.

All measurements below are from the Apple M3 studies linked with each entry. Each before/after belongs to its own cohort. Do not multiply gains across cohorts or compare resident execution after loading with fresh-process JIT/AOT time. “Speedup” means before divided by after; a value below 1 is a regression. Containing commits collect work and do not always identify its exact implementation date.

## Examples of ideas moving into Mech

- **Rust to general streaming:** FASTA submission #7 suggested period preformatting and a bounded producer/mapper pipeline. The unchanged compact Mech source measured 3.009813 → 1.823449 seconds (1.65×); expanded source measured 1.236767 → 0.964124 seconds (1.28×). These are historical output-equivalent experiments. The subsequent required-work audit disabled integer-cutoff lowering for strict FASTA; fixed-string caching and the pipeline remained disclosed.
- **Chapel to source organization:** Pair updates made temporary lifetimes and shared products explicit in Mech source: 2.028586 → 1.983660 seconds (1.02×) in the historical five-sample cohort. This was a source rewrite with validated arithmetic differences.
- **LLVM/Rust to reusable numeric machinery:** Matrix work led to typed graph simplification, row tiling, range proofs and induction experiments. Profitability depended on the unroll/worker policy; the fastest measured option left induction off.
- **Zig-inspired experiment:** Sharing Nbody products reduced instruction count but slowed execution. The separate seed/scheduling improvement was retained; the unsuccessful experiment is documented below.

## Dated changes and measured effects

### 2026-10-07 — Native f64 lowering, SIMD and explicit floating-point policies

**Change:** Lower fixed-shape ranges, gathers, combinations, reductions and updates to native loops; pack coordinates and preserve reduction order; expose FMA and algebraic powers explicitly.

**Origin and scope:** Scalar AOT backport from iros-workshop-benchmarks; SIMD/code-generation investigation against native submissions. Change kind: compiler and opt-in policy.

| Matched comparison | Before (s) | After (s) | Speedup |
| --- | ---: | ---: | ---: |
| Strict scalar to strict SIMD | 2.420990 | 2.166538 | 1.117× |
| SIMD to explicit FMA | 2.166538 | 2.029314 | 1.068× |
| Power source: strict to algebraic powers plus FMA | 9.264462 | 2.030818 | 4.562× |

**Evidence limits:** Historical cohort: do not join its absolute times to later AC-power cohorts. FMA and algebraic powers change arithmetic policy. Refined reciprocal variants lost; no universal fast-math claim. External scalar backport commit b10593b75ec8b9283ae33e4ac330c00dda9957d7 is a dependency provenance reference, not a Mech commit.

**Receipts:** [nbody/results/apple-m3-native-output-ablation-50m.json](../archive/workloads/nbody/results/apple-m3-native-output-ablation-50m.json), [nbody/results/apple-m3-v04-native-optimized-50m.json](../archive/workloads/nbody/results/apple-m3-v04-native-optimized-50m.json).

**Containing commits:** `bf9d7f2b6`.

### 2026-10-07 — Chapel-inspired pair update organization

**Change:** Share displacement times magnitude and interleave both velocity contributions per pair in counted Mech source.

**Origin and scope:** Chapel pair updates and temporary lifetime organization. Change kind: source rewrite.

| Matched comparison | Before (s) | After (s) | Speedup |
| --- | ---: | ---: | ---: |
| Original FMA source to pairwise FMA source | 2.028586 | 1.983660 | 1.023× |

**Evidence limits:** Changes accumulation order; passes energy checks and 28 full-state comparisons with documented tolerances. Depth scheduling emitted identical hot-loop code and showed no established benefit.

**Receipts:** [nbody/results/apple-m3-chapel-tricks-50m.json](../archive/workloads/nbody/results/apple-m3-chapel-tricks-50m.json), [nbody/results/apple-m3-chapel-tricks-50m.table.md](../archive/workloads/nbody/results/apple-m3-chapel-tricks-50m.table.md).

**Containing commits:** `bf9d7f2b6`.

### 2026-10-07 — Reusable matrix optimizations and profitability experiments

**Change:** Common-subexpression DAGs, hoisting, range-proved bounds removal, degree-two induction, f64x2 unrolling, row tiling, exclusive buffer reuse and smaller parallel chunks.

**Origin and scope:** Rust/LLVM row tiling, work partitioning, polynomial induction and integer denominator techniques; spectralnorm README documents the transfer. Change kind: compiler, source and worker policy.

| Matched comparison | Before (s) | After (s) | Speedup |
| --- | ---: | ---: | ---: |
| One-worker integer-coefficient diagnostic | 0.808000 | 0.638000 | 1.266× |

**Evidence limits:** 0.808 to 0.638 seconds is a diagnostic source-plus-compiler comparison with counters, not an isolated compiler-pass speedup. Induction helped slightly at unroll two and lost at unroll four; fastest selected variant left induction off.

**Receipts:** [spectralnorm/README.md](../archive/workloads/spectralnorm/README.md), [spectralnorm/results/apple-m3-optimized-5500.json](../archive/workloads/spectralnorm/results/apple-m3-optimized-5500.json), [spectralnorm/results/induction-worker-counters.json](../archive/workloads/spectralnorm/results/induction-worker-counters.json), [spectralnorm/results/induction-paired-counters.json](../archive/workloads/spectralnorm/results/induction-paired-counters.json), [spectralnorm/results/integer-coefficient-ablation.json](../archive/workloads/spectralnorm/results/integer-coefficient-ablation.json).

**Containing commits:** `bf9d7f2b6`.

### 2026-10-08 — Byte fusion, SIMD and ownership-safe storage reuse

**Change:** Fuse reverse/translate, prove 256-entry byte lookup for SIMD, reuse last-use buffers only under exclusive ownership, partition disjoint pairs and bound wrapping copies.

**Origin and scope:** General single-consumer fusion, ownership and disjoint-range reasoning. Change kind: compiler and runtime.

| Matched comparison | Before (s) | After (s) | Speedup |
| --- | ---: | ---: | ---: |
| Preserved implementation to combined optimized implementation | 0.353965 | 0.217914 | 1.624× |
| Same current source: fusion off to on | 0.226009 | 0.217914 | 1.037× |
| Same current source: copying to ownership-safe reuse | 0.244865 | 0.217914 | 1.124× |

**Evidence limits:** The preserved first implementation uses per-line input and library formatting; its 0.354 to 0.218 comparison also changes input/storage organization. It is not an isolated same-source compiler-pass gain. Same-current-source ablations separate SIMD, fusion, reuse and partitions; effects are not additive.

**Receipts:** [revcomp/results/paired-optimizations.json](../archive/workloads/revcomp/results/paired-optimizations.json), [revcomp/README.md](../archive/workloads/revcomp/README.md).

**Containing commits:** `bf9d7f2b6`.

### 2026-10-08 — Rust-inspired periodic streaming and exact arithmetic lowering

**Change:** Prove bounded arithmetic and rounded comparison thresholds from source; replay a source-proved literal period; use a bounded two-buffer producer/mapper/output pipeline.

**Origin and scope:** Rust submission #7 period preformatting and producer/mapper organization, documented in fasta README. Change kind: compiler and generic runtime.

| Matched comparison | Before (s) | After (s) | Speedup |
| --- | ---: | ---: | ---: |
| Compact exact-arithmetic stage | 3.006139 | 2.278654 | 1.319× |
| Expanded exact-arithmetic stage | 1.235646 | 1.119752 | 1.103× |
| Compact combined final implementation | 3.009813 | 1.823449 | 1.651× |
| Expanded combined final implementation | 1.236767 | 0.964124 | 1.283× |
| Expanded pipeline ablation | 1.044532 | 0.964124 | 1.083× |

**Evidence limits:** These October 8 results predate the October 9 strict required-work correction, which disabled floating-CDF-to-integer-cutoff lowering. They are historical output-equivalent experiments, not current strict qualification. Corrected strict sources retain 200,000,000 fresh LCG updates and floating comparisons. Counted Mech sources remain unchanged within each matched comparison. The final result combines several changes; most expanded arithmetic gain comes from bounded-index simplification. Period and pipeline effects cannot be added to other cohorts. Full 32-bit narrowing lost and was not selected.

**Receipts:** [fasta/results/apple-m3-exact-compare-matched-25000000.json](../archive/workloads/fasta/results/apple-m3-exact-compare-matched-25000000.json), [fasta/results/apple-m3-streaming-final-25000000.json](../archive/workloads/fasta/results/apple-m3-streaming-final-25000000.json), [fasta/README.md](../archive/workloads/fasta/README.md).

**Containing commits:** `bf9d7f2b6`.

### 2026-10-08 — General allocation lifetimes, record layouts and recursive inlining

**Change:** Use planned allocation lifetimes and record layout authority instead of per-node Box plus ownership bookkeeping; tune recursive inline budget.

**Origin and scope:** Ordinary arena/frame lifetime and recursion support; whole benchmark algorithm remains in Mech. Change kind: compiler and runtime.

| Matched comparison | Before (s) | After (s) | Speedup |
| --- | ---: | ---: | ---: |
| Recursive inline budget zero to two | 0.950268 | 0.723920 | 1.313× |

**Evidence limits:** Inline-budget comparison uses the same historical 50-line source. Later 50-to-29-line record/match/comprehension redesign is a separate source change. Abandoned allocation study is retained.

**Receipts:** [binarytrees/results/apple-m3-21.json](../archive/workloads/binarytrees/results/apple-m3-21.json), [binarytrees/README.md](../archive/workloads/binarytrees/README.md), [binarytrees/results/apple-m3-individual-box-abandoned.json](../archive/workloads/binarytrees/results/apple-m3-individual-box-abandoned.json).

**Containing commits:** `bf9d7f2b6`.

### 2026-10-09 — Canonical broadcasts, packed state tails and product reassociation

**Change:** Canonicalize single-input shuffles; optionally pack odd state tails; opt into constant-product reassociation. A separate source puts mass multiplication earlier.

**Origin and scope:** LLVM-style broadcast/lane reasoning and native code inspection. Change kind: compiler plus separate source rewrite.

| Matched comparison | Before (s) | After (s) | Speedup |
| --- | ---: | ---: | ---: |
| Unchanged compact source | 1.168187 | 1.121837 | 1.041× |
| Mass-first source plus backend changes | 1.129855 | 1.053052 | 1.073× |

**Evidence limits:** Compact comparison keeps its source. The mass-first fast comparison changes source as well as backend policies; attribute the combined effect accordingly.

**Receipts:** [nbody/experiments/20261009-local-simd/final-confirmation-50m.json](../archive/workloads/nbody/experiments/20261009-local-simd/final-confirmation-50m.json), [nbody/experiments/20261009-local-simd/post-validation.json](../archive/workloads/nbody/experiments/20261009-local-simd/post-validation.json), [nbody/experiments/20261009-local-simd/mandelbrot-regression.json](../archive/workloads/nbody/experiments/20261009-local-simd/mandelbrot-regression.json).

**Containing commits:** `bf9d7f2b6`.

### 2026-10-09 — Source compaction and ordinary function application

**Change:** Reduce source scaffolding; preserve evaluation-once application semantics and native kernels.

**Origin and scope:** Express the same work through canonical Mech forms; general transpose permutation and numeric suffix lowering. Change kind: language syntax and source rewrite.

| Matched comparison | Before (s) | After (s) | Speedup |
| --- | ---: | ---: | ---: |
| Spectral source expression rewrite (regression) | 0.084689 | 0.088730 | 0.954× |

**Evidence limits:** Nbody compaction 32/37 to 20/25 lines preserved object bytes. Application migration preserved 14 non-spectral compute objects and passed 174 comparisons across 81 input cases. Small timing changes do not establish a speedup. The nine-line spectral source adds intermediate reciprocal rounding and multiplication. It was slower in nine of ten paired rounds; the faithful twelve-line form was restored. Application syntax itself is not the demonstrated cause.

**Receipts:** [Nbody source compaction](../archive/workloads/nbody/experiments/20261009-source-compact/source-compaction.json), [strict source correction](../archive/validation/work-audit/20261009/audit.json), [function-application-audit/20261009T171437Z/RESULTS.md](../archive/compiler/function-application-audit/20261009T171437Z/RESULTS.md), [function-application-audit/20261009T171437Z/application-v3/verification.json](../archive/compiler/function-application-audit/20261009T171437Z/application-v3/verification.json), [function-application-audit/20261009T171437Z/application-v3/spectral-confirmation-10.json](../archive/compiler/function-application-audit/20261009T171437Z/application-v3/spectral-confirmation-10.json).

**Containing commits:** `bf9d7f2b6`.

### 2026-10-10 — Shared admission, JIT reuse and typed resident interpretation

**Change:** Share parsed documents between frontends, reparse only changed text, reuse admitted control IR, release parse storage; interpret independent coefficients in typed tiles of at most 32 independent elements/coefficient calls with whole-invocation unsigned proofs and checked fallback; inline count dispatch.

**Origin and scope:** General dependency/dispatch investigation; reusable coefficient batches rather than a cached matrix formula. Change kind: compiler and interpreter runtime.

| Matched comparison | Before (s) | After (s) | Speedup |
| --- | ---: | ---: | ---: |
| Resident spectral norm | 5.184886 | 0.457014 | 11.345× |
| JIT Pi digits | 0.719950 | 0.447466 | 1.609× |
| JIT FASTA | 1.126172 | 0.765849 | 1.470× |
| JIT binary trees | 0.733148 | 0.525069 | 1.396× |
| JIT Mandelbrot | 1.066208 | 0.783310 | 1.361× |
| JIT fannkuch | 2.476235 | 2.020614 | 1.225× |
| JIT Nbody | 1.628762 | 1.380457 | 1.180× |
| Resident fannkuch (regression) | 59.393436 | 61.607569 | 0.964× |

**Evidence limits:** Three randomized rounds: 135 full-workload samples, 54 semantic checks and fifteen identical AOT objects. Fastest measured source is chosen independently per execution path; this is a combined change. Resident timing begins after loading/activation; JIT uses whole fresh-process time including compilation. Do not compare these boundaries as a single pass. Resident fannkuch regressed 3.7%. Before and after are separate completed cohorts with fresh AOT controls, not one randomized old/new paired batch; the AOT control geometric-mean ratio was 0.999029530.

**Receipts:** [execution-modes/20261010-final/README.md](../archive/compiler/execution-modes/20261010-final/README.md), [execution-modes/20261010-final/summary.json](../archive/compiler/execution-modes/20261010-final/summary.json), [execution-modes/20261010-final/timings.json](../archive/compiler/execution-modes/20261010-final/timings.json), [execution-modes/20261010-final/snapshots.json](../archive/compiler/execution-modes/20261010-final/snapshots.json).

**Containing commits:** `bf9d7f2b6`.

### 2026-10-11 — Consumer grouping and register-pressure scheduling

**Change:** Schedule generic native graph regions and simplify the square accumulation seed.

**Origin and scope:** LLVM consumer grouping and C++/Chapel temporary lifetime/register-pressure inspection. Change kind: compiler policy.

| Matched comparison | Before (s) | After (s) | Speedup |
| --- | ---: | ---: | ---: |
| Compact region-eight scheduling | 1.119698 | 1.089513 | 1.028× |
| Fast-source control | 1.046597 | 1.047539 | 0.999× |

**Evidence limits:** Unchanged 20-line compact source; all thirty state bits preserved in the recorded comparisons. Fast source fresh control showed no gain.

**Receipts:** [nbody/experiments/20261011-competitor-techniques/confirmation-50m.json](../archive/workloads/nbody/experiments/20261011-competitor-techniques/confirmation-50m.json), [nbody/experiments/20261011-competitor-techniques/README.md](../archive/workloads/nbody/experiments/20261011-competitor-techniques/README.md), [nbody/experiments/20261011-competitor-techniques/final-object-verification.json](../archive/workloads/nbody/experiments/20261011-competitor-techniques/final-object-verification.json).

**Containing commits:** `bf9d7f2b6`.

### 2026-10-11 — Rejected shared products; retained seed and schedule policy

**Change:** Investigate arithmetic sharing and compare it independently with square-seed and region-eight scheduling.

**Origin and scope:** Zig-style shared displacement-times-magnitude products. Change kind: compiler opt-in experiment and selected policy.

| Matched comparison | Before (s) | After (s) | Speedup |
| --- | ---: | ---: | ---: |
| Shared-product experiment (regression) | 1.052555 | 1.084063 | 0.971× |
| Seed plus region-eight confirmation | 1.052555 | 1.038264 | 1.014× |
| Independent seed plus region-eight replication | 1.054019 | 1.039486 | 1.014× |

**Evidence limits:** Sharing reduced static instructions from 282 to 244 but made the recorded run slower. The winning change was seed simplification plus region-eight scheduling, not the shared-product pass. Source remains unchanged.

**Receipts:** [nbody/experiments/20261011-shared-products/confirmation-50m.json](../archive/workloads/nbody/experiments/20261011-shared-products/confirmation-50m.json), [nbody/experiments/20261011-shared-products/replication-50m.json](../archive/workloads/nbody/experiments/20261011-shared-products/replication-50m.json), [nbody/experiments/20261011-shared-products/README.md](../archive/workloads/nbody/experiments/20261011-shared-products/README.md), [nbody/experiments/20261011-shared-products/native-audit.json](../archive/workloads/nbody/experiments/20261011-shared-products/native-audit.json).

**Containing commits:** `bf9d7f2b6`.

### 2026-10-11 — Existing region-size policy beats scheduling prototypes

**Change:** Select the already-existing region-24 policy and restore all five experimental compiler edits.

**Origin and scope:** Dependency/scheduling exploration following native submission audits. Change kind: policy selection; no production compiler change.

| Matched comparison | Before (s) | After (s) | Speedup |
| --- | ---: | ---: | ---: |
| Region eight to existing region twenty-four | 1.041305 | 1.039142 | 1.002× |
| Independent replication | 1.041377 | 1.039063 | 1.002× |

**Evidence limits:** Two fifteen-round cohorts show about 0.2% lower elapsed time. Production compiler and source were unchanged; this is policy tuning, not a new compiler pass.

**Receipts:** [nbody/experiments/20261011-scheduling/confirmation-50m.json](../archive/workloads/nbody/experiments/20261011-scheduling/confirmation-50m.json), [nbody/experiments/20261011-scheduling/replication-50m.json](../archive/workloads/nbody/experiments/20261011-scheduling/replication-50m.json), [nbody/experiments/20261011-scheduling/README.md](../archive/workloads/nbody/experiments/20261011-scheduling/README.md), [nbody/experiments/20261011-scheduling/restored-source-verification.json](../archive/workloads/nbody/experiments/20261011-scheduling/restored-source-verification.json).

**Containing commits:** `bf9d7f2b6`.

### 2026-10-07/09 — General count, bigint and regex operations

**Change:** Optimize immutable dependency scheduling and packed extraction; use general counting containers and partitions, reusable GMP cells/direct quotient operations and generic byte-regex operations.

**Origin and scope:** Reuse general Rust/native libraries as intended by Mech; packed-key and counting techniques compared with Rust/Julia/Chapel. Change kind: library/runtime and separate source variants.

**Evidence limits:** No isolated before/after speedup is asserted here without a matched receipt. The withdrawn eight-line k-nucleotide host shortcut was replaced by counted 17/24-line Mech bodies. The retained projects for the measured regex submissions pin regex 1.13.1. Rust `regex::bytes` supplies the general regex operations; the timing does not measure a Mech-generated regex engine.

**Receipts:** [knucleotide/README.md](../archive/workloads/knucleotide/README.md), [pidigits/README.md](../archive/workloads/pidigits/README.md), [regexredux/README.md](../archive/workloads/regexredux/README.md).

The [regex timing report](../archive/workloads/regexredux/results/apple-m3-ac-normal-20261009.json) records the `--keep-project` build commands corresponding to the retained [serial dependency lock](../archive/workloads/regexredux/.build/mech-regexredux.project/Cargo.lock) and [async dependency lock](../archive/workloads/regexredux/.build/mech-regexredux-async.project/Cargo.lock).

**Containing commits:** `bf9d7f2b6`.

### 2026-10-11 — Ordinary array state forms and arrow mutation correctness

**Change:** Reduce Mandelbrot source state scaffolding from 20 to 11 and 29 to 16 lines; preserve mutation and return the updated state from arrow bodies.

**Origin and scope:** Uiua array/state comparisons prompted exploration of ordinary Mech array forms. Change kind: source expressiveness and correctness.

**Evidence limits:** Several source/execution variants were compared. A byte-identical native object for the equivalent row form does not establish a compiler speedup. Arrow mutation repair is a correctness fix; do not advertise an unmeasured runtime gain.

**Receipts:** [array-state sources and arrow repair](../archive/workloads/mandelbrot/experiments/20261011-array-state/design.txt), [native code comparison](../archive/workloads/mandelbrot/experiments/20261011-array-state/validation-current/codegen-comparison.json), [compiler identity and focused tests](../archive/workloads/mandelbrot/experiments/20261011-array-state/evidence/compiler-pins.json), and [original source forms](../archive/workloads/mandelbrot/README.md).

**Containing commits:** `005d983df`, `c3396db09`.

### 2026-10-11 — Batched array interpreter integration and a retained regression

**Change:** Integrate the batched interpreter while preserving the existing f64/control/collection dispatch.

**Origin and scope:** General f32 array execution support. Change kind: capability and interpreter integration.

| Matched comparison | Before (s) | After (s) | Speedup |
| --- | ---: | ---: | ---: |
| Default resident fannkuch confirmation | 56.117233 | 59.300908 | 0.946× |

These historical measurements cover loaded interpretation, including input and complete output. Preparation is excluded; the raw report retains whole-process time separately. They are separate from the current language comparison's whole-process interpreter timings.

**Evidence limits:** Ninety full runs preserve capability evidence. Same-package static control excludes driver-package identity as the explanation; cause of the regression is not isolated.

**Receipts:** [interpreter-integration/20261011/README.md](../archive/compiler/interpreter-integration/20261011/README.md), [interpreter-integration/20261011/fannkuch-confirmation.json](../archive/compiler/interpreter-integration/20261011/fannkuch-confirmation.json), [interpreter-integration/20261011/package-control.json](../archive/compiler/interpreter-integration/20261011/package-control.json).

**Containing commits:** `45c6837ab`, `dac4c942b`.

### 2026-10-11/12 — Language gap repairs and pending algebraic floating point

**Change:** Add canonical form support and audit an explicit-f64 algebraic prototype on bounded semantic cases.

**Origin and scope:** General tuple/arrow/frame/bigint support; explicit floating-point policy investigation. Change kind: correctness/capability and bounded experiment.

**Evidence limits:** Language-gap study preserved fifteen prior native objects; multiple changes prevent isolated timing attribution. Algebraic prototype has zero qualified full timing runs: strict policy changed zero compared bits, broader policies changed 67 rows per copy, including special values. No claimed codegen or full-workload speedup; production resident policy unchanged.

**Receipts:** [language-gaps/20261011/results/summary.json](../archive/validation/language-gaps/20261011/results/summary.json), [interpreter-algebraic/20261012/revisions/explicit-f64-v5/preparation/report.json](../archive/compiler/interpreter-algebraic/20261012/revisions/explicit-f64-v5/preparation/report.json), [interpreter-algebraic/20261012/revisions/explicit-f64-v5/review-evidence-v1/report.json](../archive/compiler/interpreter-algebraic/20261012/revisions/explicit-f64-v5/review-evidence-v1/report.json).

**Containing commits:** `c3396db09`, `dac4c942b`.

### 2026-10-09 — Required-work correction and transitive scalar helpers

The compiler follows pure transitive scalar helpers inside matrix comprehensions and rejects impurity/recursion. The strict spectral source restores all four required functions. Strict FASTA disables floating-CDF-to-integer-cutoff lowering, executes every fresh LCG update and retains floating comparisons; fixed ALU string caching and pipeline behavior remain disclosed.

All 51 native-sequence tests passed, and rebuilding 13 unchanged programs preserved their native compute objects. Five-sample full medians for the corrected endpoints were spectral 0.088514667 s, compact FASTA 1.227297416 s and expanded FASTA 0.573187541 s. These are corrected strict endpoints; they do not isolate a pass speedup. [Required-work audit](../archive/validation/work-audit/20261009/README.md), [build identities](../archive/validation/work-audit/20261009/builds.json) and [raw timings](../archive/validation/work-audit/20261009/timings.json) preserve the distinction. Containing commit: `bf9d7f2b6`.

### 2026-10-07 — Mandelbrot masks and recurrence organization

The comparison includes [Chapel #3's eight-pixel grouping](../archive/workloads/mandelbrot/upstream/mandelbrot-chapel-3.chpl) and Rust #4's Boolean-mask/integer arithmetic. Chapel #3 checks escape every recurrence; the retained Mech source explicitly groups five recurrence steps per check. Full FMA [failed the complete official N=200 bitmap check](../archive/workloads/mandelbrot/results/apple-m3-16000.json) and was rejected; recurrence-only contraction preserved the recorded output checks. Source/grouping/worker forms have separate measurements, so this entry makes no isolated-pass timing claim. The [Mandelbrot study](../archive/workloads/mandelbrot/README.md) describes the source and arithmetic policies. Containing commit: `bf9d7f2b6`.

## Maintaining this history

After each Mech optimization experiment, append an entry to the ledger and this document with the source/compiler/library/policy scope, inspiration, unchanged-work validation, exact before/after cohort, timing boundary and receipt paths. Record rejected ideas and regressions as well as selected changes. If there is no matched timing, say so. Preserve the old inputs, sources and reports. Retain exact sources, reports, and version identifiers for reproducibility.

### 2026-10-22 — Janet-inspired pi extraction reuse

The [paired pi-digits study](../experiments/mech/pidigits-performance-v1/RESULTS.md)
transfers a source-level arithmetic reuse from Janet into Mech. After extracting
from `3*q+r`, adding the unchanged `q` forms `4*q+r`; the second actual division
still executes. Existing general bigint operations suffice. The compiler already
had quotient-only division for equal-sign operands, so that runtime optimization
is not credited as a new change.

Across seven shuffled serial rounds, unchanged Mech takes **0.3128 seconds
(1.08× optimized Mech AOT)** and the shorter candidate **0.2901 seconds (1.00×)**:
7.3% less time. In the same cohort, unchanged published Rust #3 takes **0.3097
seconds (1.07×)** and Janet **0.3083 seconds (1.06×)**. All 35 full outputs match.
Actual GMP witnesses verify 44,908 divisions in every program and exactly 22,454
fewer multiplications in each Mech candidate. Both candidates beat their paired
parent in all seven rounds.

The shorter form changes physical rows 38 → 37, UTF-8 bytes 2,050 → 2,045,
deterministic gzip bytes 726 → 713, and BPE tokens 715 → 713. These do not establish
normalized LOC or minimal source. The original sources, unsuccessful diagnostic
attempt, all samples, library captures and generated objects remain retained;
the experiment itself did not change the canonical catalog. Its three Mech
cohorts were subsequently [admitted and published](../experiments/mech/pidigits-pages-v1/README.md),
retaining all older samples and source forms.

### 2026-10-22 — Streamed record compaction

The [reverse-complement study](../experiments/mech/revcomp-streaming-v1/RESULTS.md)
removes a generic input memory pass ([compiler PR #910](https://github.com/mech-lang/mech/pull/910)). Single-byte record prefixes with an empty
join separator now compact line endings directly from buffered input. The Mech
application and emitted Cranelift compute object are unchanged.

Across seven shuffled serial rounds, Mech changes from **0.1437 s (1.12× optimized
Mech AOT)** to **0.1283 s (1.00×)**, 10.7% less elapsed time. Unchanged published
Rust takes **0.1097 s (0.86×)**. All 35 full outputs pass, and all 61 old/new bounded
behaviors match. Eleven existing extended FASTA source limitations remain
explicit; they are not claimed as successful reference checks. Eight relevant
runtime tests pass, including 2,736 differential parser cases.

This is a runtime improvement, with full-process startup and I/O included. AC
power and low-power settings are recorded; nonzero swap and missing frequency
telemetry limit generalization. Raw samples, original inputs, source snapshots,
failed launch preflight and compiler identity remain retained. Website catalog
timings are unchanged pending separate admission.

### 2026-10-22 — Reuse completed record storage

Existing phase diagnostics identify input and output as the dominant remaining
reverse-complement costs. The [buffer reuse study](../experiments/mech/revcomp-buffer-reuse-v1/RESULTS.md)
returns uniquely owned byte storage after a mapped result has been written,
retaining at most one allocation for later input. Shared views and live captures
are not reclaimed. Application bytes and the native compute object stay unchanged.

In a new matched seven-round cohort, compaction-only Mech takes **0.1293 s
(1.05× new Mech AOT)** and buffer reuse takes **0.1229 s (1.00×)**: another 5.0%
less time. The original parent takes **0.1433 s (1.17×)** in this same cohort,
so the combined reduction is 14.3%. Unchanged Rust takes **0.1107 s (0.90×)**.
The candidate improves both matched controls in every round. Peak RSS falls
from 248.4 MiB to 125.1 MiB. These effects are not pooled with older cohorts.

All 35 full outputs pass and all 61 old/new bounded behaviors match; eleven
pre-existing broader FASTA source limitations remain explicit. Ten runtime tests
pass, including 2,736 differential parser cases with storage recycling. A later
test-only refinement produces byte-identical measured executable bytes. Its
first rebuild refusal and successful corrected rebuild are preserved. Default
power settings, nonzero changing swap, and missing frequency/temperature traces
limit extrapolation. [Compiler PR #910](https://github.com/mech-lang/mech/pull/910)
contains both runtime improvements. No website timings are replaced by this packet.

The two streamed-record improvements were subsequently [admitted and
published](../experiments/mech/revcomp-pages-v1/README.md) as four separate Mech
runtime configurations with 28 fresh samples. Every historical source, source
count, attribution record and timing remains intact. Build `5da585f5c98f3a15` is
live and all 41 served assets match the tested local manifest.

### 2026-10-22 — Rejected native text-output buffer policies

The [output-buffer study](../experiments/mech/revcomp-output-buffer-v1/RESULTS.md)
confirms a duplicate copy between native formatting spans and a larger stream
buffer. Real Cranelift-generated kernels and inner-writer pointer/call witnesses
prove that all four proposed policies can bypass the extra copy. None improves
whole-process elapsed time, so the compiler checkout is restored to `fca1ba1f7`.

In the first seven-round cohort, current Mech takes **0.1236 s (1.00× fresh Mech
AOT)**. The 2 MiB and 4 MiB policies take **0.1252 s (1.013×)** and **0.1327 s
(1.074×)**; Rust takes **0.1108 s (0.897×)**. In a separate seven-round cohort,
current Mech takes **0.1234 s (1.00×)**, the 256/128 KiB policy **0.1373 s
(1.113×)**, and the 1 MiB/512 KiB policy **0.1263 s (1.023×)**; Rust takes
**0.1093 s (0.885×)**. Cohorts are not pooled and no outlier is removed.

All 63 full outputs and nine official small outputs pass. Both three-way input
comparisons retain identical behavior on 61 cases, including eleven existing
extended-source limitations. Every candidate passes thirteen runtime tests,
including 240 generated-kernel boundary checks. All 781 owned processes close.
Source, compute objects, raw observations, power/swap scope and rejected patches
remain retained; production and published timings are unchanged. Copy avoidance
alone does not establish a runtime gain, and allocation/I/O/scheduling causes
remain unisolated.

### 2026-12-24 — FASTA with proven integer bounds and ordered scan output

The compiler uses unsigned upper bounds to remove overflow guards when the largest possible sum or product fits. It counts packed comparison masks directly. The runtime formats proven independent scan blocks in their own disjoint output slices and writes completed batches in order while workers compute the next batch.

On the unchanged short source, elapsed time fell from **0.300417 s to 0.126144 s** (2.382× speedup). With the prior runtime, the new generated code took 0.187623 s. These medians use 12 fresh processes per build on an Apple M3 with AC power. Peak physical footprint rose from 3.7 MB to 11.2 MB in separate profiles. All builds keep `MECH_CONTROL_EXACT_FLOAT_COMPARE=0`. Each random draw retains the floating division and probability comparisons. The output contains 254,166,745 bytes and matches the [suite digest](../../../tools/qualification/lean_run.py).

[Source variants, measured stages and raw observations](../experiments/mech/fasta-ordered-scan-v1/README.md) · [Compiler and runtime changes](https://github.com/mech-lang/mech/compare/ac1e2721b2432f16e164040dfe17def5d7c00d68...58d6fe20dcfb5d4211c2ff2c44065f100c551a3c)

### 2026-12-24 — Native counters, exact quotients and record construction

The compiler packs independent bounded counters, shortens byte-selection dependencies and stores groups of compact references together. The runtime schedules independent ranges on demand, keeps ordered reductions and uses high limbs to certify exact integer quotients. A separate Binary Trees source revision groups independent reads and expands one more constructor level.

| Change | Previous | New | Speedup | Runs per build |
| --- | ---: | ---: | ---: | ---: |
| Fannkuch Redux · same source | 1.338312 s | 0.679439 s | 1.970× | 8 |
| Pi Digits · same source | 0.278142 s | 0.229985 s | 1.209× | 8 |
| Binary Trees · same source | 0.154455 s | 0.106605 s | 1.449× | 12 |
| Binary Trees · source and grain on the new compiler | 0.106605 s | 0.095293 s | 1.119× | 12 |
| Binary Trees · combined | 0.154455 s | 0.095293 s | 1.621× | 12 |

Whole-process medians from separate matched trials on one Apple M3, running on AC power. The Binary Trees source change is measured against the original program on the new compiler. All ten full-size programs passed validation under one compiler revision.

[Release measurements and source](../experiments/mech/native-aot/20261224-01/README.md) · [Legality and regression checks](../experiments/mech/native-aot/20261224-01/legality.md) · [Raw stage observations](../experiments/mech/native-aot/20261224-01/stages.json)

### 2026-12-24 — Idiomatic Mech in ten native workloads

Bracket indexing by a sort permutation, state machines, matches and filtered
comprehensions now reach the native gather, loop and scan implementations.
K-nucleotide went from 0.428632 s to 0.425748 s (1.0068×). The first rewrite
of Fannkuch Redux went from 0.683107 s to 0.695360 s (0.9824×). Mandelbrot
and N-body produced byte-identical executables. Every entry passed its
bounded cases and matched the full output on each of 12 paired launches.

A second study reran the three changed executables with slower medians in all
six orders alongside their revisions and the original controls. Grouped reads
and larger construction batches brought Binary Trees to 0.093066 s against
0.094451 s (1.0149×). Separate complete batches and a carry test on the old
digit brought Fannkuch Redux to 0.675077 s against 0.683137 s (1.0119×).
FASTA measured 0.129551 s against 0.130054 s (1.0039×), with six faster and
six slower rounds.

[All ten programs, compiler changes and paired observations](../experiments/mech/native-aot/20261224-02/README.md)
