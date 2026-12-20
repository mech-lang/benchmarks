# Standard slice copies slow the leased path

Check24i scored **72/81 and 76/81 with reuse** and **81/81 at both levels with fresh setup**. That returns to the original fixture totals of tuned 17. The median of the nine short reused fixtures went from 15.54 ns on check24h to 32.51 ns, against 16.24 ns for C. Reject the change.

On the [length panel](../short24/results24i/summary.md) Mech lost all 272 reuse comparisons under both timing rules and passed every fresh comparison. Replacing the two short copies with standard slice operations still produced two timing groups. The first two prefix lengths with three through seven input bytes took 18–20 ns by group median. The other combinations took about 32–34 ns. The result does not isolate a processor cause. The only stable build close to 16 ns across the short panel so far uses Arc for the lease.

Relative to check24g, Mech slowed on 240 of the 272 reused cases and on 246 fresh cases. Against check24h the corresponding counts were 264 and 241. The Level 6 alternating control missed with reuse, at 31.86 ns for Mech and 15.06 ns for C. The 4 KiB case won nine of the twelve rounds but lost the v3 comparison, so it remains a miss.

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

[Every timing change](../results24i/all.csv), [per-round counts](paired.csv), [disagreements](disagreements.csv) and [full counts](counts.csv) retain both setup policies, the two peers and the alternating controls. Only the [default and tuned 17 runs](../../../history-workers/comparison-17/findings.md) include Silesia.

## Misses and changed decisions

Elapsed time per call in ns for Mech / C. The table includes every miss on either measure for check24i and every original verdict that changed relative to check24h or tuned 17. The final column counts individual rounds for check24i.

| Level | Policy | Input | Tuned 17 | Check24h | Check24i | Faster / tie / slower |
|---|---|---|---:|---:|---:|---:|
| 6 | reuse | empty | 22.95 / 13.83 | 14.97 / 14.81 | 42.16 / 36.17 | 1 / 0 / 11 |
| 12 | reuse | empty | 22.26 / 13.51 | 14.93 / 14.04 | 32.10 / 13.92 | 0 / 0 / 12 |
| 6 | reuse | one-stored | 24.46 / 16.11 | 15.54 / 16.28 | 31.90 / 16.19 | 0 / 0 / 12 |
| 12 | reuse | one-stored | 24.33 / 16.03 | 15.87 / 16.44 | 31.86 / 15.87 | 0 / 0 / 12 |
| 6 | reuse | seven-stored-prefix | 24.90 / 18.35 | 16.11 / 18.07 | 33.45 / 17.94 | 0 / 0 / 12 |
| 12 | reuse | seven-stored-prefix | 24.41 / 17.95 | 16.40 / 18.43 | 33.98 / 17.70 | 0 / 0 / 12 |
| 6 | reuse | eight-literals | 23.92 / 15.62 | 15.38 / 16.07 | 32.51 / 15.95 | 0 / 0 / 12 |
| 6 | reuse | eight-overlap | 23.72 / 15.71 | 15.46 / 15.99 | 32.23 / 16.24 | 0 / 0 / 12 |
| 6 | reuse | eight-literals-prefix | 24.09 / 15.91 | 16.64 / 16.11 | 32.59 / 16.24 | 0 / 0 / 12 |
| 6 | reuse | reymont-prefix-1024 | 12762.10 / 10127.69 | 12991.94 / 10158.60 | 12932.11 / 10129.71 | 0 / 0 / 12 |
| 12 | reuse | reymont-prefix-1024 | 57183.47 / 55930.10 | 56943.55 / 56195.56 | 56688.18 / 56208.32 | 3 / 0 / 9 |
| 6 | reuse | prefix-natural-1024 | 12740.60 / 10131.73 | 13081.31 / 10430.77 | 12768.81 / 10313.82 | 0 / 0 / 12 |
| 12 | reuse | prefix-natural-1024 | 57220.42 / 56174.06 | 56606.84 / 55938.84 | 56647.85 / 55942.21 | 4 / 0 / 8 |
| 6 | reuse | prefix-natural-4096 | 24752.93 / 24309.50 | 25482.07 / 25503.00 | 25476.21 / 25351.14 | 9 / 0 / 3 |

## Length and prefix control

The first group has no prefix and one or four through seven input bytes. The second has one to three bytes in both spans or an empty input and a two- or three-byte prefix. The remaining group excludes both. Each cell shows median Mech / C elapsed ns over both levels, capacities and orders with reused callers. The total is elapsed / process CPU in ms over 1,671,168 single-threaded Mech calls.

| Build | First 40 | Second 88 | Remaining 144 | Mech min–max ns | Mech total ms |
|---|---:|---:|---:|---:|---:|
| check23d | 17.68 / 16.11 | 17.97 / 14.85 | 17.86 / 16.19 | 16.76–18.76 | 30.292 / 31.450 |
| check24f | 15.99 / 15.71 | 16.26 / 14.87 | 16.28 / 16.03 | 15.34–17.29 | 27.411 / 28.645 |
| check24g | 30.13 / 15.81 | 15.99 / 14.83 | 15.77 / 16.09 | 15.06–30.80 | 30.238 / 31.493 |
| check24h | 15.71 / 16.19 | 31.33 / 15.08 | 16.20 / 16.36 | 13.92–32.59 | 35.214 / 36.497 |
| check24i | 19.88 / 15.95 | 32.43 / 14.83 | 32.80 / 16.15 | 18.03–34.71 | 48.926 / 49.966 |

[All lengths and prefixes](../short24/results24i/summary.md) include both peers and both policies. The [new ledger](../short24/results24i/ledger.csv) covers all 544 cases with changes against [check24g](../short24/results24i/from24g.csv) and [check24h](../short24/results24i/from24h.csv). The [raw records](../short24/raw24i/) retain both directions.

## Total timed work on fixtures and alternating inputs

Each cell covers 129,480 calls and shows elapsed / process CPU seconds / maximum threads. [Exact totals](../results24i/totals.csv) include worker CPU.

| Build | Reuse Mech | Reuse C | Fresh Mech | Fresh C |
|---|---:|---:|---:|---:|
| default17 | 12.7591 / 12.7517 / 1 | 7.7587 / 7.7556 / 1 | 12.8016 / 12.7958 / 1 | 8.3078 / 8.3029 / 1 |
| tuned17 | 5.3130 / 5.3191 / 4 | 7.7633 / 7.7588 / 1 | 5.3435 / 5.3513 / 4 | 8.3222 / 8.3170 / 1 |
| check23d | 5.3053 / 5.3125 / 4 | 7.7707 / 7.7677 / 1 | 5.3402 / 5.3469 / 4 | 8.3368 / 8.3322 / 1 |
| check24f | 5.3047 / 5.3131 / 4 | 7.7987 / 7.7953 / 1 | 5.3437 / 5.3520 / 4 | 8.3576 / 8.3526 / 1 |
| check24g | 5.3094 / 5.3169 / 4 | 7.8116 / 7.8080 / 1 | 5.3412 / 5.3492 / 4 | 8.3418 / 8.3382 / 1 |
| check24h | 5.3077 / 5.3166 / 4 | 7.7957 / 7.7927 / 1 | 5.3353 / 5.3439 / 4 | 8.3377 / 8.3337 / 1 |
| check24i | 5.3129 / 5.3212 / 4 | 7.8086 / 7.8030 / 1 | 5.3473 / 5.3545 / 4 | 8.3453 / 8.3397 / 1 |

## Verification

The [plan](../BUILD-24i.md) and [pre-timing commit](https://github.com/mech-lang/benchmarks/commit/c17806d08) pin the M1 executable, archive and shared inputs. The run used macOS 27.2.1, Apple Clang 17.0.0 and Rust 1.96.0-nightly. [All 413 selected native tests](../check24i/checks/native.log), [external checks](../check24i/checks/) and all output checks passed. [Line counts](builds.csv) show +264/−156 runtime, +333/−114 wrapper, +79 tests and no changes to code generation or Mech program source relative to f8ee48d4e1. The [runtime patch](../check24i/changes.patch) is experimental. It made no change to the production compiler.

Run `python3 -B verify24i.py | cmp - rounds24i/builds.csv` from the fixture-check folder. The [replay script](../verify24i.py) checks the original [fixture log](../check24i/m1/raw.txt), prior controls, every short-input record and the per-input changes in new folders. A release still needs an integrated build, ownership review, full qualification and independent M3 and blind checks.
