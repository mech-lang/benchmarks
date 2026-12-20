# Single-use prepayment wins 318 of 324 fixture comparisons

The [single-use work debit](../BUILD-29.md) and standard Arc result passed 77/81 fixtures at Level 6 and 79/81 at Level 12 with reuse on M1. Fresh passed 81/81 at both levels. All 324 v3 and paired decisions agreed. The full default and tuned runs remain [28](../../../history-workers/comparison-28/findings.md). No new Silesia time comes from this fixture check.

| Build | Level 6 reused | Level 6 fresh | Level 12 reused | Level 12 fresh |
|---|---:|---:|---:|---:|
| Default 28 | 49 | 58 | 3 | 6 |
| Tuned 28 | 72 | 81 | 76 | 81 |
| Arc with ledger ID, 24f | 73 | 81 | 77 | 81 |
| Arc with single-use debit, 29 | 77 | 81 | 79 | 81 |

## Six fixture losses and the alternating control

All rows below use reused contexts. Columns show elapsed ns per call and rounds won out of twelve. The alternating control has its own row outside the 81 fixtures.

| Level | Input | Mech | C | Mech rounds |
|---|---|---:|---:|---:|
| 6 | Empty | 39.35 | 35.60 | 0 |
| 12 | Empty | 19.08 | 17.29 | 1 |
| 6 | Eight literals with prefix | 15.22 | 15.10 | 0 |
| 6 | Natural 1 KiB | 12,053.08 | 9,641.81 | 0 |
| 6 | Reymont 1 KiB | 12,049.73 | 9,867.61 | 0 |
| 12 | Reymont 1 KiB | 52,886.42 | 52,601.48 | 3 |
| 6 | Alternating eight literals and empty | 14.57 | 14.36 | 0 |

Natural and Reymont have identical bytes. Level 12 natural won eight rounds at 52,331.31 / 52,447.56 ns. Its duplicate lost. These long calls do not take the scalar append path. At Level 6 the 4 KiB and 8 KiB natural inputs passed with eleven and nine round wins. The first empty comparison in 24f won by separate medians but lost eleven rounds. It lost by both measures here.

The [complete changes](changes.csv) cover each peer and timing, CPU, threads and per-round comparisons against seven prior builds. Mech slowed on 21 of 324 fixture rows relative to 24f, C on 28. Relative to tuned 28 the counts were 18 and 77. The median ratio of new to old fixture time against 24f was 0.936 for Mech and 0.945 for C. The C change makes attributing the total improvement to the work debit unreliable.

## Length and order

Across the [272 short reused comparisons](../short24/results29/ledger.csv), 119 won by both rules, up from 98 on 24f. In ascending order the median Mech / C ratio fell from 1.038 to 1.009. In descending order it fell from 1.039 to 1.007. The range was 14.16–16.20 ns for Mech, with 60 and 59 wins respectively. [All 544 changes against 24f](short.csv) include the fresh rows and both orders. [Short totals](../short24/results29/totals.csv) count all workers. These are separate observations and leave the original empty times intact.

## Checks and cost

The [before](../check29/checks/enter24f.s) and [after](../check29/checks/enter29.s) entries show the root counter update becoming a load and an exhaustion check. The lease and reference-count updates remain. [423 native checks](../check29/checks/native.log) passed. The [package checks](../check29/checks/) include concurrent callers, mixed C and C++ transfer, limits and preserved failures. The first preflight found a compressed archive before any collection. Restoring its bytes passed the frozen hash. The [fixture raw data](../check29/m1/raw.txt) and [length panel](../short24/raw29/) replayed to identical ledgers using `python3 -B compare_leaf.py 29 check24f` from the parent directory.

The [pin](../check29/pin.json) records macOS 27.2.1 on Apple M1 with Apple clang 17 and rustc 1.96.0-nightly. The full patch relative to f8ee48d4e1 adds 199 and removes 98 runtime lines, adds 333 and removes 114 wrapper lines, and adds 93 test lines. No compiler code generation or Mech program changes. This is a separately linked diagnostic library. The transfer ABI requires review before integration.

[Fixture and control totals](totals.csv) include 129,480 calls for each role. Reused Mech took 5.066 elapsed / 5.075 process CPU seconds and fresh took 5.097 / 5.106, with up to four threads. Single-threaded C took 7.479 / 7.479 and 8.029 / 8.028 respectively.
