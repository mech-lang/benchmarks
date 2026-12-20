# Keeping branches cost two wins and selecting only existing values cost six

Neither [control](../BUILD-22-branches.md) recovered a miss. Both used the original scope for comparison reuse. The second also lost the recently recovered 128-byte biased fixture by 0.49 ns. That gap counts under the protocol, though a single timing does not establish a reliable difference of that size.

| M1 fixtures | L6 reuse | L6 fresh | L12 reuse | L12 fresh | Mech slower / 324 | C slower / 324 |
|---|---:|---:|---:|---:|---:|---:|
| Default 17 | 49/81 | 58/81 | 3/81 | 7/81 | 324 | 172 |
| Tuned 17 | 72/81 | 81/81 | 76/81 | 81/81 | — | — |
| All phases | 71/81 | 80/81 | 77/81 | 81/81 | 202 | 166 |
| Keep branches | 70/81 | 81/81 | 76/81 | 81/81 | 196 | 150 |
| Select only available values | 68/81 | 79/81 | 76/81 | 81/81 | 253 | 156 |

The [branch build](../check22-branch/counts.csv) changed static instruction counts in one of the 126 matched functions. That function gained 18 conditional branches and lost 16 stack operations. The [second build](../check22-leaves/choices.txt) simplified 17 choices in five functions. Neither improved reused natural 4 KiB, which rose from 24.753 µs to 25.914 and 26.756 µs respectively. The corresponding C times were 24.310, 24.369 and 24.572 µs. First empty reused measurements were 49.11 ns and 23.28 ns on Mech, 36.09 ns and 13.92 ns on C.

## Every verdict that changed in these two builds

All changes below are losses at Level 6 relative to tuned 17. Times are Mech / C in µs. See [all 328 comparisons](all.csv) for per-input changes to elapsed time and process CPU, plus thread counts, both policies and the alternating controls.

| Build | Case | Lifetime | Tuned 17 | Trial |
|---|---|---|---:|---:|
| Branch | heldout-window-32767 | Reuse | 355.458 / 365.396 | 367.167 / 366.396 |
| Branch | prefix-natural-32768 | Reuse | 354.834 / 365.917 | 372.375 / 367.396 |
| Available values | 128-biased-dynamic | Reuse | 5.06996 / 5.50968 | 5.44234 / 5.44185 |
| Available values | reymont-prefix-16384 | Reuse | 159.667 / 164.396 | 164.980 / 160.917 |
| Available values | prefix-natural-8192 | Reuse | 54.785 / 57.104 | 58.167 / 57.070 |
| Available values | prefix-natural-16384 | Reuse | 160.729 / 162.646 | 165.459 / 163.500 |
| Available values | reymont-prefix-1024 | Fresh | 13.486 / 13.637 | 13.858 / 13.776 |
| Available values | prefix-natural-1024 | Fresh | 13.349 / 13.963 | 13.688 / 13.664 |

[Totals](totals.csv) include 129,480 calls per role. With reuse, the branch build took 5.308 s elapsed and 5.318 s CPU on Mech, 7.753 s and 7.748 s on C. The second took 5.307 s and 5.315 s on Mech, 7.750 s and 7.745 s on C. Mech used up to four threads for Level 6 and one for Level 12. C used one. Totals depend on batch sizes. The verdict uses individual medians.

The [branch](../check22-branch/m1/) and [available-value](../check22-leaves/m1/) transcripts each replayed to a byte-identical ledger. The compiler and runtime match the [comparison screen](../BUILD-22.md), on an Apple M1 running macOS 27.2.1, Apple Clang 17.0.0 and Rust 1.96.0-nightly. Only the Level 6 config changed between these builds. Each passed the public consumer, capacity, denial, shared context and lifetime checks before timing. No Silesia results are inferred.
