# One macOS mapping threshold retains 48 full-file wins

The tuned build won **72/81 at Level 6 and 76/81 at Level 12 with reused setup**, and **81/81 at both levels with fresh setup**. It won **12/12 Silesia files in each of the four comparisons**. That is 358/372 overall, unchanged from build 17. Default fell from 117 to 116. Both builds missed the joint target on the M1.

| Level | Setup | Tuned fixtures | Default fixtures | Tuned Silesia | Default Silesia |
|---|---|---:|---:|---:|---:|
| 6 | Reuse | 72/81 | 49/81 | 12/12 | 0/12 |
| 6 | Fresh | 81/81 | 58/81 | 12/12 | 0/12 |
| 12 | Reuse | 76/81 | 3/81 | 12/12 | 0/12 |
| 12 | Fresh | 81/81 | 6/81 | 12/12 | 0/12 |

## What changed

The [runtime change](https://github.com/mech-lang/mech/commit/719b1140acc7fdad509d1a61e0c27b982bdb9b5c) removes a separate 16-page threshold for four-byte alignment. Every private zero-filled numeric allocation uses the same 64-page minimum when the platform's page alignment suffices. The [integrated build](https://github.com/mech-lang/mech/commit/cec8de0b834b7a33e60e8fecde2e81ab56857f7b) preserves the budget, failure and transfer rules. The new test reproduced the exception at 512 KiB, then passed across all supported alignments and the first unsupported one. All [420 native tests](../proof-28/native.log) passed. The patch adds three runtime lines and removes six, and adds 22 test lines. It changes zero compiler, interface, configuration and Mech source lines.

The [census](../proof-28/census.csv) found no previous tuned fixture mapping in the affected size range. Small differences in elapsed times do not establish an allocator speedup. The [separate compiler experiment](../../call-profiles/fixture-check/decline27/README.md) that reordered scalar selections still failed read verification and contributed no code to this build.

## Losses and regressions

- The [tuned verdicts](counts.csv) agreed on all 372 comparisons using both separate medians and paired differences. Nine short stored calls lost with reuse. Natural and Reymont share their 1 KiB prefix and lost at both levels. Natural 4 KiB also missed at Level 6. [Every miss](changes.md) includes the previous result for both peers.
- The full tuned Level 6 empty time of 50.70 ns missed the 50 ns target. A [separate order check](../order-28/README.md) found 22.30 and 22.87 ns. All nine short cases still lost to C in both repeats. Default lost one fresh 32-byte fixture at Level 12 by the published rule, despite winning eight rounds. It passed both repeats. The original scores stand.
- Versus the previous tuned build, Mech slowed on 207 of 324 fixture rows and 12 of 48 full-file rows. C slowed on 192 and eight. Relative to the previous default build, Mech slowed on 81 and 28 rows, C on 75 and 24. [Every Silesia time change](silesia-deltas.md) includes both peers, both configurations and both lifetimes. The largest tuned Mech slowdown was Webster at Level 6 with reuse, up 21.246 ms while C fell 10.017 ms. The narrowest tuned full-file win was x-ray with Level 12 reuse at 0.9895 times C.

## Time and resources

Each cell shows total elapsed / process CPU seconds including workers for 129,576 calls across fixtures, files and controls. Tuned Mech used up to four threads at Level 6 and one at Level 12. Default and C used one. The [full tables](README.md) include file-level elapsed time, CPU and threads. [Totals](totals.csv) include worker starts. The [tuned](tuned-changes.csv) and [default](default-changes.csv) ledgers include every change from the matching prior configuration.

| Configuration | Mech reuse | C reuse | Mech fresh | C fresh |
|---|---:|---:|---:|---:|
| Tuned | 126.546 / 141.604 | 154.677 / 154.597 | 126.050 / 140.988 | 154.672 / 154.583 |
| Default | 251.015 / 250.747 | 149.747 / 149.674 | 251.582 / 251.276 | 150.895 / 150.682 |

The [plan and build hashes](https://github.com/mech-lang/benchmarks/commit/091477211) preceded timing. The [tuned](../../results/m1-native28/raw.txt) and [default](../../results/m1-nativedefault28/raw.txt) transcripts replayed in fresh directories to identical ledgers and reports. All derived tables also reproduced. The Apple M1 ran macOS 27.2.1, rustc 1.96.0-nightly (ec818fda3) and Apple clang 17.0.0. These are diagnostic links using the run 17 compiler and checked objects with the independently rebuilt runtime. M3 and blind review remain outstanding.
