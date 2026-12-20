# Final-drop synchronization leaves the same 40 slow cases

Check24j scored **77/81 at both levels with reuse** by v3. Only 75 Level 6 results passed the paired check. Both fresh groups passed 81/81. At 314/324 under both measures, this trial trails [check24g](../rounds24f/README.md) by one and [check24h](../rounds24h/README.md) by three. Keep the synchronization change experimental.

All 40 affected short measurements improved relative to check24g. Their median fell from 30.13 to 28.95 ns. They still took 28.52–29.78 ns, with no overlap with the other 232 cases at 15.14–16.72 ns. This change alone leaves the split intact. Mech slowed on 102 of the 272 reused panel comparisons and 79 fresh ones. C slowed on 133 and 125 respectively. The new worker won 106 reused comparisons by v3 and 107 by the paired rule. All 272 fresh comparisons passed both measures.

The 4 KiB and 8 KiB Level 6 fixture calls each won six and lost six rounds. Both passed v3 but missed the signed paired median by 36 and 875 ns respectively. The reused alternating Level 6 control still lost at 15.54 ns for Mech versus 14.89 ns for C. Empty, one-byte and both 1 KiB text cases missed at both levels. Each 1 KiB pair has identical input bytes.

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

[Every timing change](../results24j/all.csv), [per-round counts](paired.csv), [disagreements](disagreements.csv) and [full counts](counts.csv) retain both setup policies, the two peers and the alternating controls. Only the [default and tuned 17 runs](../../../history-workers/comparison-17/findings.md) include Silesia.

## Misses and changed decisions

Elapsed time per call in ns for Mech / C. The table includes every miss on either measure for check24j and every original verdict that changed relative to check24g or tuned 17. The final column counts individual rounds for check24j.

| Level | Policy | Input | Tuned 17 | Check24g | Check24j | Faster / tie / slower |
|---|---|---|---:|---:|---:|---:|
| 6 | reuse | empty | 22.95 / 13.83 | 29.54 / 25.19 | 29.66 / 25.19 | 0 / 0 / 12 |
| 12 | reuse | empty | 22.26 / 13.51 | 15.10 / 13.55 | 15.99 / 13.55 | 0 / 0 / 12 |
| 6 | reuse | one-stored | 24.46 / 16.11 | 30.56 / 15.62 | 29.83 / 16.24 | 0 / 0 / 12 |
| 12 | reuse | one-stored | 24.33 / 16.03 | 30.19 / 16.15 | 29.17 / 16.07 | 0 / 0 / 12 |
| 6 | reuse | seven-stored-prefix | 24.90 / 18.35 | 16.24 / 17.78 | 16.03 / 18.23 | 12 / 0 / 0 |
| 12 | reuse | seven-stored-prefix | 24.41 / 17.95 | 15.46 / 18.39 | 15.54 / 17.94 | 12 / 0 / 0 |
| 6 | reuse | eight-literals | 23.92 / 15.62 | 15.54 / 15.79 | 15.95 / 16.19 | 9 / 1 / 2 |
| 6 | reuse | eight-overlap | 23.72 / 15.71 | 15.50 / 15.95 | 15.46 / 16.20 | 11 / 1 / 0 |
| 6 | reuse | eight-literals-prefix | 24.09 / 15.91 | 15.50 / 15.67 | 15.54 / 16.19 | 10 / 1 / 1 |
| 6 | reuse | reymont-prefix-1024 | 12762.10 / 10127.69 | 13085.35 / 10288.98 | 12915.98 / 10398.52 | 0 / 0 / 12 |
| 12 | reuse | reymont-prefix-1024 | 57183.47 / 55930.10 | 56419.35 / 55872.32 | 56561.16 / 56435.47 | 5 / 0 / 7 |
| 6 | reuse | prefix-natural-1024 | 12740.60 / 10131.73 | 12921.39 / 10321.89 | 12959.68 / 10330.65 | 0 / 0 / 12 |
| 12 | reuse | prefix-natural-1024 | 57220.42 / 56174.06 | 56614.26 / 56236.55 | 56127.02 / 55823.94 | 5 / 0 / 7 |
| 6 | reuse | prefix-natural-4096 | 24752.93 / 24309.50 | 25318.50 / 25303.57 | 24860.07 / 24919.64 | 6 / 0 / 6 |
| 6 | reuse | prefix-natural-8192 | 54784.67 / 57104.17 | 56257.00 / 58131.83 | 56111.17 / 56229.17 | 6 / 0 / 6 |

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

[All lengths and prefixes](../short24/results24j/summary.md) include both peers and both policies. The [new ledger](../short24/results24j/ledger.csv) covers all 544 cases with changes against [check24g](../short24/results24j/from24g.csv). The [raw records](../short24/raw24j/) retain both directions.

## Total timed work on fixtures and alternating inputs

Each cell covers 129,480 calls and shows elapsed / process CPU seconds / maximum threads. [Exact totals](../results24j/totals.csv) include worker CPU.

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

## Verification

The [plan and ownership argument](../BUILD-24j.md) and [pre-timing commit](https://github.com/mech-lang/benchmarks/commit/71b3aee72) pin the M1 executable and both disassemblies. The exchange stayed at the same address. Moving the acquire fence onto the final-drop path shifted the following lease function by one instruction. Timing alone cannot separate the effect of the exchange from that layout change.

On Apple M1 with macOS 27.2.1, Apple Clang 17.0.0 and Rust 1.96.0-nightly the [413 selected native tests](../check24j/checks/native.log) and [external checks](../check24j/checks/) passed. These include 3,072 teardown iterations and 24,576 rejected calls with a retained output per level. The [source counts](builds.csv) relative to f8ee48d4e1 are +266/−140 runtime, +333/−114 wrapper, +79 tests, and zero change to code generation or Mech source. The trial retains the proof and resource checks, caller, wrapper, shared program objects and C peer of check24g.

Run `python3 -B compare_copies.py 24j --verify` in the fixture-check directory to replay the [fixture transcript](../check24j/m1/raw.txt), the earlier controls and the short panels in new directories. All generated comparisons matched. Both ownership variants need independent review before integration. The [last full qualification](../../../history-workers/comparison-17/findings.md) remains at 358/372 with tuned Silesia scores of 12/12 for both policies and levels. No experimental fixture build has a new full-file or M3 result.
