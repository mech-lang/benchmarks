# MechDeflate with equal setup on Apple M1

| Level | Setup | Default fixtures | Tuned fixtures | Default files | Tuned files |
|---|---|---:|---:|---:|---:|
| 6 | Both reused | 49/81 | 69/81 | 0/12 | 12/12 |
| 6 | Both fresh | 58/81 | 80/81 | 0/12 | 12/12 |
| 12 | Both reused | 3/81 | 76/81 | 0/12 | 12/12 |
| 12 | Both fresh | 7/81 | 81/81 | 0/12 | 12/12 |

**Tuned Mech won all 48 full-file comparisons and lost 18 fixture comparisons.** The [findings](history-workers/comparison-12/findings.md) at e089ed2305 account for the two recovered nci wins and the two lost fixture wins. See [every file change](history-workers/comparison-12/README.md), [all 376 matched cases](history-workers/comparison-12/all.csv), [page rejections](history-workers/feedback-12/README.md), [compiler verification](history-workers/proof-12/README.md) and the [earlier size sweep](size-sweep/comparison-11b/changes.md). The joint timing gate remains open.

## Previous default and tuned comparison on M1

| Level | Setup | Default fixtures | Tuned fixtures | Default files | Tuned files |
|---|---|---:|---:|---:|---:|
| 6 | Both reused | 49/81 | 70/81 | 0/12 | 11/12 |
| 6 | Both fresh | 58/81 | 81/81 | 0/12 | 11/12 |
| 12 | Both reused | 3/81 | 76/81 | 0/12 | 12/12 |
| 12 | Both fresh | 7/81 | 81/81 | 0/12 | 12/12 |

**Neither build passed the joint gate.** The [default and tuned retest](history-workers/comparison-10/README.md) at ea394ed77b includes all 48 full-file deltas, both C runs, process CPU and threads. [All 376 matched cases](history-workers/comparison-10/all.csv) include the four changing-length controls. Independent replay matched each ledger and report byte for byte. See the [proof and alternate compressor checks](history-workers/proof-10/README.md), [rejection counts](history-workers/README.md) and [separate feedback experiment](history-workers/feedback-10/README.md).

## First source-derived history and small calls on M1

| Level | Setup | Fixtures, 3 → 6b | Full files, 3 → 6b |
| --- | --- | ---: | ---: |
| 6 | Both reused | 69 → 70 of 81 | 10 → 11 of 12 |
| 6 | Both fresh | 80 → 80 of 81 | 10 → 11 of 12 |
| 12 | Both reused | 76 → 76 of 81 | 11 → 12 of 12 |
| 12 | Both fresh | 81 → 81 of 81 | 12 → 12 of 12 |

**The joint gate failed.** See [every file and policy change](history-workers/comparison-6b/README.md),
[all 376 matched pairs](history-workers/comparison-6b/all.csv), [raw run](results/m1-native6b/README.md),
[page counts and limitations](history-workers/README.md) and the [independent link details](history-workers/build-6b/README.md).
The 6b measurements used the tuned configuration. Each later candidate needs its own frozen identity.

## Previous native work and context reuse on M1

| Level | Panel | Reused before → after | Fresh before → after |
|---|---|---:|---:|
| 6 | Fixtures | 69 → 69 of 81 | 79 → 80 of 81 |
| 6 | Silesia | 12 → 10 of 12 | 12 → 10 of 12 |
| 12 | Fixtures | 76 → 76 of 81 | 81 → 81 of 81 |
| 12 | Silesia | 12 → 11 of 12 | 12 → 12 of 12 |

[Candidate 3 failed the joint test](results/before-after-3/README.md). All pinned output checks passed. The default build was rejected before timing.

## Original equal-setup baseline

| Level | Panel | Both reused | Both fresh |
|---|---|---:|---:|
| 6 | Fixtures | 69/81 | 79/81 |
| 6 | Silesia | 12/12 | 12/12 |
| 12 | Fixtures | 76/81 | 81/81 |
| 12 | Silesia | 12/12 | 12/12 |

Mech lost 19 of 372 comparisons. Two Level 6 cases lost even with fresh setup, reymont-prefix-1024 and prefix-natural-1024. A loss under either policy fails the run. The historical asymmetric timers charge only libdeflate for creating and freeing its compressor. V3 uses the matched worker's ownership rules for both compressors, rotates four roles and verifies output before and after timing.

[Per-case elapsed time, CPU, threads and verdicts](results/m1-baseline/ledger.csv) · [Previous matched B and v3 side by side](results/m1-baseline/comparison.csv) · [Raw observations](results/m1-baseline/raw.txt) · [Protocol](PLAN.md)

The comparison joins the main fixtures and Silesia panels of [qualification 04](../integrity-1217/finish-results/qualification-04/ledger.csv) by level, panel, case and policy. Both runs use the same tuned archive. The sample schedules differ. Treat differences as descriptive. No default build, compiler change, M3 run or blind review is included.

## Alternating lengths

With reuse, alternating 8 and 0 bytes on each call took Mech 1,302 ns at Level 6, 3.59 times its fixed-length mean. At Level 12 it took 5,285 ns, 1.06 times the mean. The first empty Level 6 reading was also unusually slow for both implementations. The diagnostic changes both input length and cache eligibility, so it does not isolate the cost of evaluating a work formula.

## Timed batches

| Role | Elapsed seconds | Process CPU seconds | Threads per call | Worker starts |
|---|---:|---:|---:|---:|
| Mech reused | 125.0900 | 138.9953 | 1–4 | 228 |
| Mech fresh | 125.5043 | 139.2234 | 1–4 | 228 |
| libdeflate reused | 154.2418 | 153.8293 | 1 | 0 |
| libdeflate fresh | 154.4514 | 153.9737 | 1 | 0 |

Each row sums 129,576 timed calls, including the diagnostic. Thread counts include the caller and observed starts averaged within a batch. Process CPU includes workers. See the [recorded environment and hashes](baseline.json) and [generated report](results/m1-baseline/README.md). Commit 5533d2a37 froze the protocol and build before collection on Apple M1 with macOS 27.2.1, Apple clang 17.0.0 and rustc 1.96.0-nightly.

The benchmark adds 333 lines of collection and scoring code and 53 lines of tests. Compiler, runtime and Mech source changes are zero. Run `python3 -B -m unittest test_qualify` in this directory to exercise both policies, missing observations, corruption, alternating input lengths, loss replay and overwrite protection.
