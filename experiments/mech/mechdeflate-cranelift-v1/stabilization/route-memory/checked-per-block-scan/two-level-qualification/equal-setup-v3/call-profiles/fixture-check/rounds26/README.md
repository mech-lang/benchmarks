# The same 40 short inputs took twice as long with a word flag

The [word-width trial](../BUILD-26.md) won **76/81 at Level 6 and 78/81 at Level 12 with reused setup** on the Apple M1. Both fresh scores were 81/81. Its 315 joint passes out of 324 match the byte flag. Keep the two-owner lease experimental.

[Acquisition](../check26/checks/acquire-26.s) and [release](../check26/checks/drop-check26.s) exchange a full word at the same addresses as the [byte acquisition](../check26/checks/acquire-24g.s) and [byte release](../check26/checks/drop-check24g.s). The slower group on the broader short panel had exactly the same membership. Median Mech time there rose from 30.13 to 30.60 ns. The other 232 reuse measurements went from 15.87 to 15.83 ns. The two groups stayed separated in both directions at both capacities. Widening the atomic alone did not resolve the split.

The short panel produced 109 v3 reuse passes, 107 paired passes and 105 passing both, out of 272. All 272 fresh comparisons passed both. Relative to the byte flag, Mech slowed on 136 reuse and 117 fresh rows. C slowed on 142 and 117 respectively. Level 6's separate alternating control lost under reuse at 15.50 / 15.26 ns, Mech / C.

Two Level 6 fixture verdicts depended on the statistic. Eight-byte overlap lost under v3 and passed the paired rule. Natural 4 KiB passed v3 by 8.86 ns but won only four rounds. At Level 12, the two labels for the same 1 KiB text split, with Reymont passing and natural missing. This is insufficient evidence for a change in text compression.

## Matched fixture results

The four groups use the original v3 rule. The last score requires both the v3 comparison and the paired median to pass. All groups have 81 cases. The last column counts rows slower than tuned 17 on the same policy, separately for each peer.

| Build | L6 reuse | L6 fresh | L12 reuse | L12 fresh | Both rules out of 324 | Slower Mech / C |
|---|---:|---:|---:|---:|---:|---:|
| default17 | 49 | 58 | 3 | 7 | 117 | 324 / 172 |
| tuned17 | 72 | 81 | 76 | 81 | 309 | 0 / 0 |
| check23d | 72 | 81 | 77 | 81 | 311 | 174 / 180 |
| check24f | 73 | 81 | 77 | 81 | 311 | 181 / 220 |
| check24g | 76 | 81 | 77 | 81 | 315 | 209 / 232 |
| check24h | 77 | 81 | 78 | 81 | 317 | 194 / 214 |
| check24i | 72 | 81 | 76 | 81 | 310 | 203 / 242 |
| check24j | 77 | 81 | 77 | 81 | 314 | 156 / 230 |
| check26 | 76 | 81 | 78 | 81 | 315 | 195 / 231 |

[Every timing change](../results26/all.csv), [per-round counts](paired.csv), [disagreements](disagreements.csv) and [full counts](counts.csv) retain both setup policies, the two peers and the alternating controls. Only the [default and tuned 17 runs](../../../history-workers/comparison-17/findings.md) include Silesia.

## Misses and changed decisions

Elapsed time per call in ns for Mech / C. The table includes every miss on either measure for check26 and every original verdict that changed relative to check24g or tuned 17. The final column counts individual rounds for check26.

| Level | Policy | Input | Tuned 17 | Check24g | Check26 | Faster / tie / slower |
|---|---|---|---:|---:|---:|---:|
| 6 | reuse | empty | 22.95 / 13.83 | 29.54 / 25.19 | 15.87 / 13.83 | 0 / 0 / 12 |
| 12 | reuse | empty | 22.26 / 13.51 | 15.10 / 13.55 | 15.50 / 13.92 | 0 / 0 / 12 |
| 6 | reuse | one-stored | 24.46 / 16.11 | 30.56 / 15.62 | 30.36 / 16.15 | 0 / 0 / 12 |
| 12 | reuse | one-stored | 24.33 / 16.03 | 30.19 / 16.15 | 30.64 / 16.20 | 0 / 0 / 12 |
| 6 | reuse | seven-stored-prefix | 24.90 / 18.35 | 16.24 / 17.78 | 15.75 / 17.99 | 12 / 0 / 0 |
| 12 | reuse | seven-stored-prefix | 24.41 / 17.95 | 15.46 / 18.39 | 15.99 / 18.27 | 12 / 0 / 0 |
| 6 | reuse | eight-literals | 23.92 / 15.62 | 15.54 / 15.79 | 15.67 / 15.83 | 7 / 1 / 4 |
| 6 | reuse | eight-overlap | 23.72 / 15.71 | 15.50 / 15.95 | 16.07 / 15.83 | 6 / 1 / 5 |
| 6 | reuse | eight-literals-prefix | 24.09 / 15.91 | 15.50 / 15.67 | 15.58 / 15.95 | 8 / 0 / 4 |
| 6 | reuse | reymont-prefix-1024 | 12762.10 / 10127.69 | 13085.35 / 10288.98 | 12980.52 / 10295.69 | 0 / 0 / 12 |
| 12 | reuse | reymont-prefix-1024 | 57183.47 / 55930.10 | 56419.35 / 55872.32 | 56379.71 / 56465.05 | 7 / 0 / 5 |
| 6 | reuse | prefix-natural-1024 | 12740.60 / 10131.73 | 12921.39 / 10321.89 | 12993.29 / 10208.32 | 0 / 0 / 12 |
| 12 | reuse | prefix-natural-1024 | 57220.42 / 56174.06 | 56614.26 / 56236.55 | 56412.65 / 56125.00 | 3 / 0 / 9 |
| 6 | reuse | prefix-natural-4096 | 24752.93 / 24309.50 | 25318.50 / 25303.57 | 25062.50 / 25071.36 | 4 / 0 / 8 |

## Length and prefix control

The first group has no prefix and one or four through seven input bytes. The second has one to three bytes in both spans or an empty input and a two- or three-byte prefix. The remaining group excludes both. Each cell shows median Mech / C elapsed ns over both levels, capacities and orders with reused callers. The total is elapsed / process CPU in ms over 1,671,168 single-threaded Mech calls.

| Build | First 40 | Second 88 | Remaining 144 | Mech min–max ns | Mech total ms |
|---|---:|---:|---:|---:|---:|
| check23d | 17.68 / 16.11 | 17.97 / 14.85 | 17.86 / 16.19 | 16.76–18.76 | 30.292 / 31.450 |
| check24f | 15.99 / 15.71 | 16.26 / 14.87 | 16.28 / 16.03 | 15.34–17.29 | 27.411 / 28.645 |
| check24g | 30.13 / 15.81 | 15.99 / 14.83 | 15.77 / 16.09 | 15.06–30.80 | 30.238 / 31.493 |
| check24h | 15.71 / 16.19 | 31.33 / 15.08 | 16.20 / 16.36 | 13.92–32.59 | 35.214 / 36.497 |
| check24i | 19.88 / 15.95 | 32.43 / 14.83 | 32.80 / 16.15 | 18.03–34.71 | 48.926 / 49.966 |
| check24j | 28.95 / 15.97 | 15.83 / 14.81 | 15.79 / 16.15 | 15.14–29.78 | 29.893 / 31.000 |
| check26 | 30.60 / 16.03 | 15.87 / 14.79 | 15.81 / 16.05 | 15.14–31.62 | 30.386 / 31.491 |

[All lengths and prefixes](../short24/results26/summary.md) include both peers and both policies. The [new ledger](../short24/results26/ledger.csv) covers all 544 cases with changes against [check24g](../short24/results26/from24g.csv). The [raw records](../short24/raw26/) retain both directions.

## Total timed work on fixtures and alternating inputs

Each cell covers 129,480 calls and shows elapsed / process CPU seconds / maximum threads. [Exact totals](../results26/totals.csv) include worker CPU.

| Build | Reuse Mech | Reuse C | Fresh Mech | Fresh C |
|---|---:|---:|---:|---:|
| default17 | 12.7591 / 12.7517 / 1 | 7.7587 / 7.7556 / 1 | 12.8016 / 12.7958 / 1 | 8.3078 / 8.3029 / 1 |
| tuned17 | 5.3130 / 5.3191 / 4 | 7.7633 / 7.7588 / 1 | 5.3435 / 5.3513 / 4 | 8.3222 / 8.3170 / 1 |
| check23d | 5.3053 / 5.3125 / 4 | 7.7707 / 7.7677 / 1 | 5.3402 / 5.3469 / 4 | 8.3368 / 8.3322 / 1 |
| check24f | 5.3047 / 5.3131 / 4 | 7.7987 / 7.7953 / 1 | 5.3437 / 5.3520 / 4 | 8.3576 / 8.3526 / 1 |
| check24g | 5.3094 / 5.3169 / 4 | 7.8116 / 7.8080 / 1 | 5.3412 / 5.3492 / 4 | 8.3418 / 8.3382 / 1 |
| check24h | 5.3077 / 5.3166 / 4 | 7.7957 / 7.7927 / 1 | 5.3353 / 5.3439 / 4 | 8.3377 / 8.3337 / 1 |
| check24i | 5.3129 / 5.3212 / 4 | 7.8086 / 7.8030 / 1 | 5.3473 / 5.3545 / 4 | 8.3453 / 8.3397 / 1 |
| check24j | 5.2962 / 5.3027 / 4 | 7.7996 / 7.7961 / 1 | 5.3481 / 5.3537 / 4 | 8.3367 / 8.3327 / 1 |
| check26 | 5.3135 / 5.3220 / 4 | 7.8214 / 7.8160 / 1 | 5.3434 / 5.3506 / 4 | 8.3523 / 8.3490 / 1 |

## Checks and scope

The [plan and hashes](https://github.com/mech-lang/benchmarks/commit/a1c3228f4) preceded both measurements. The [fixture transcript](../check26/m1/raw.txt) and the two short-panel transcripts replayed byte for byte to their original ledgers. Run `python3 -B verify26.py` from the parent directory to verify both sets and regenerate the CSV comparisons in a temporary directory. All [413 native tests](../check26/checks/native.log) passed with debug assertions and overflow checking. The [public and cross-language tests](../check26/checks/) include both release orders, shared-context races, preserved denials and calls through the old header. A first test link ran out of disk space. The successful retry used unchanged source and compiler settings.

This trial changed only the ownership representation relative to check24g. Relative to f8ee48d4e1 the complete experimental patch adds 262 and removes 140 runtime lines, adds 333 and removes 114 wrapper lines, and adds 79 test lines. Compiler code generation and Mech sources are unchanged. The separate benchmark replay tool adds 54 lines. The [pin](../check26/pin.json) records macOS 27.2.1, rustc 1.96.0-nightly (ec818fda3) and Apple clang 17.0.0. The internal lease interface and its ownership safety still require review.
