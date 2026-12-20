# Five short fixture gains and nine remaining misses

On Apple M1 with macOS 27.2.1, check24g passed **76/81 and 77/81 with reuse** at Levels 6 and 12. Both fresh groups passed 81/81. All five new passes relative to tuned 17 held up in paired rounds. One-byte inputs took nearly twice as long as on check24f. These are separately linked runtime trials. The [most recent full run](../../../history-workers/comparison-17/findings.md) remains at 358/372, with 12/12 for each of the four tuned Silesia groups. Only the two 17 builds include Silesia. No build qualifies.

## Matched fixtures

Each score is **v3 / paired**. The [v3 decision](../../../PLAN.md) compares independent medians. The [paired check](../rounds23/README.md) takes the median of signed Mech minus C elapsed time per call within the same round. Both count ties as passes. Each fixture column has 81 inputs. The short columns summarize elapsed time over the same nine reused cases through eight bytes at Level 6 and seven bytes at Level 12.

| Build | L6 reuse | L6 fresh | L12 reuse | L12 fresh | Total of 324 | Short Mech / C ns | Mech / C rows slower than tuned 17 |
|---|---:|---:|---:|---:|---:|---:|---:|
| default17 | 49 / 49 | 58 / 58 | 3 / 3 | 7 / 7 | 117 / 117 | 151.77 / 15.99 | 324 / 172 |
| tuned17 | 72 / 71 | 81 / 81 | 76 / 76 | 81 / 81 | 310 / 309 | 24.09 / 15.91 | 0 / 0 |
| check23d | 72 / 72 | 81 / 81 | 77 / 77 | 81 / 81 | 311 / 311 | 17.78 / 15.99 | 174 / 180 |
| check24 | 71 / 72 | 81 / 81 | 76 / 76 | 81 / 81 | 309 / 310 | 19.17 / 16.19 | 199 / 162 |
| check24b | 72 / 71 | 81 / 81 | 76 / 76 | 81 / 81 | 310 / 309 | 17.70 / 15.87 | 181 / 166 |
| check24c | 73 / 73 | 81 / 81 | 77 / 78 | 81 / 81 | 312 / 313 | 17.42 / 15.91 | 195 / 200 |
| check24e | 74 / 73 | 81 / 81 | 77 / 78 | 81 / 81 | 313 / 313 | 17.42 / 16.11 | 187 / 184 |
| check24f | 73 / 72 | 81 / 81 | 77 / 77 | 81 / 81 | 312 / 311 | 15.99 / 15.75 | 181 / 220 |
| check24g | 76 / 77 | 81 / 81 | 77 / 77 | 81 / 81 | 315 / 316 | 15.54 / 15.95 | 209 / 232 |

The [full time changes](../results24f/all.csv) include both peers, process CPU, thread count, all regressions and four alternating controls. [Paired rounds](paired.csv) retain wins, ties and losses. [Disagreements](disagreements.csv) identify every change between the two scoring methods. Neither set of scores measures statistical confidence. In particular, both peers slowed down on many rows. The alternating Level 6 check24g control missed with reuse at 15.46 / 15.38 ns.

## Remaining check24g losses and changed passes

All rows below used reused contexts. Time columns are Mech / C elapsed ns per call. The final column counts the 12 individual rounds.

| Level | Fixture | Tuned 17 | Check24f | Check24g | Paired difference ns | Faster / tied / slower |
|---|---|---:|---:|---:|---:|---:|
| 6 | empty | 22.95 / 13.83 | 31.41 / 36.21 | 29.54 / 25.19 | +4.313 | 0 / 0 / 12 |
| 12 | empty | 22.26 / 13.51 | 15.75 / 13.88 | 15.10 / 13.55 | +1.505 | 0 / 0 / 12 |
| 6 | one-stored | 24.46 / 16.11 | 15.99 / 15.75 | 30.56 / 15.62 | +14.894 | 0 / 0 / 12 |
| 12 | one-stored | 24.33 / 16.03 | 15.79 / 15.67 | 30.19 / 16.15 | +14.283 | 0 / 0 / 12 |
| 6 | seven-stored-prefix | 24.90 / 18.35 | 16.32 / 18.35 | 16.24 / 17.78 | -1.994 | 12 / 0 / 0 |
| 12 | seven-stored-prefix | 24.41 / 17.95 | 16.19 / 17.70 | 15.46 / 18.39 | -2.400 | 12 / 0 / 0 |
| 6 | eight-literals | 23.92 / 15.62 | 15.99 / 15.71 | 15.54 / 15.79 | -0.244 | 10 / 0 / 2 |
| 6 | eight-overlap | 23.72 / 15.71 | 15.79 / 15.71 | 15.50 / 15.95 | -0.326 | 10 / 0 / 2 |
| 6 | eight-literals-prefix | 24.09 / 15.91 | 16.72 / 15.87 | 15.50 / 15.67 | -0.244 | 8 / 3 / 1 |
| 6 | reymont-prefix-1024 | 12762.10 / 10127.69 | 12957.66 / 10631.71 | 13085.35 / 10288.98 | +2595.419 | 0 / 0 / 12 |
| 12 | reymont-prefix-1024 | 57183.47 / 55930.10 | 57132.39 / 56402.55 | 56419.35 / 55872.32 | +553.742 | 4 / 0 / 8 |
| 6 | prefix-natural-1024 | 12740.60 / 10131.73 | 12974.45 / 10322.58 | 12921.39 / 10321.89 | +2589.387 | 0 / 0 / 12 |
| 12 | prefix-natural-1024 | 57220.42 / 56174.06 | 56564.52 / 56330.65 | 56614.26 / 56236.55 | +215.065 | 5 / 0 / 7 |
| 6 | prefix-natural-4096 | 24752.93 / 24309.50 | 25300.57 / 25008.93 | 25318.50 / 25303.57 | -214.357 | 7 / 0 / 5 |

The 4 KiB case loses by about 15 ns under v3 despite winning seven rounds. It remains a miss. The two natural 1 KiB cases share their input bytes. They account for two labels per level. The Level 6 gap there is 2.6–2.8 µs. The empty Level 6 passes in check24e and check24f each lost eleven rounds. A change of 0.001 ns in the paired seven-byte Level 12 result on check24c is too small to rely on.

## What changed

* [Work identities](../BUILD-24.md) reserve ranges of unique identities for exclusive storage. Deferring construction of the exceptional value on success improved the short median from 19.17 to 17.70 ns. Neither trial established a benefit over the existing single-identity policy. Subsequent trials keep that policy.
* [Split entry](../BUILD-24c.md) separates the checked lease path from the independent owned path. The short stack frame fell from 272 to 176 bytes. Flattening the owner tag did not improve the short median. The duplicate check24d build was identified before timing and excluded in the plan.
* [Direct transfer](../BUILD-24f.md) passes the address of an exclusive output allocation to the result slot. Rust releases it when the slot is released. Check24f transfers an Arc reference. Check24g uses a two-owner allocation with an atomic flag. Both require a safety and compatibility review before integration. The one-byte regressions in both levels on check24g warrant a controlled repeat.
* All six builds use the same compiled Mech objects, C peer and caller. The runtime and its matched header vary. No production Mech source or codec settings changed. [Build and line counts](builds.csv) separate code generation, runtime, wrapper and tests relative to f8ee48d4e1. For check24g this is +262/−140 runtime, +333/−114 wrapper, +79 tests and zero code generation or program changes.

The [check24f tests](../check24f/checks/) and [check24g tests](../check24g/checks/) each passed 413 selected native tests. External checks include C11, C++11, the earlier header, retained output during denials, drop races, concurrent users, work and memory limits. Stress tests cannot establish that manual ownership is sound.

## Total timed work

Each cell covers 129,480 timed calls for the named role over all fixtures and alternating controls. It shows elapsed seconds / total process CPU seconds / maximum threads. [Exact totals](../results24f/totals.csv) include worker CPU. C is single threaded. The largest Mech thread count is four at Level 6 and one at Level 12.

| Build | Reused Mech | Reused C | Fresh Mech | Fresh C |
|---|---:|---:|---:|---:|
| default17 | 12.7591 / 12.7517 / 1 | 7.7587 / 7.7556 / 1 | 12.8016 / 12.7958 / 1 | 8.3078 / 8.3029 / 1 |
| tuned17 | 5.3130 / 5.3191 / 4 | 7.7633 / 7.7588 / 1 | 5.3435 / 5.3513 / 4 | 8.3222 / 8.3170 / 1 |
| check23d | 5.3053 / 5.3125 / 4 | 7.7707 / 7.7677 / 1 | 5.3402 / 5.3469 / 4 | 8.3368 / 8.3322 / 1 |
| check24 | 5.3156 / 5.3230 / 4 | 7.7781 / 7.7739 / 1 | 5.3483 / 5.3553 / 4 | 8.3213 / 8.3174 / 1 |
| check24b | 5.3083 / 5.3165 / 4 | 7.7700 / 7.7668 / 1 | 5.3483 / 5.3551 / 4 | 8.3136 / 8.3091 / 1 |
| check24c | 5.3077 / 5.3148 / 4 | 7.7856 / 7.7819 / 1 | 5.3401 / 5.3472 / 4 | 8.3319 / 8.3275 / 1 |
| check24e | 5.3059 / 5.3155 / 4 | 7.7806 / 7.7751 / 1 | 5.3339 / 5.3422 / 4 | 8.3344 / 8.3291 / 1 |
| check24f | 5.3047 / 5.3131 / 4 | 7.7987 / 7.7953 / 1 | 5.3437 / 5.3520 / 4 | 8.3576 / 8.3526 / 1 |
| check24g | 5.3094 / 5.3169 / 4 | 7.8116 / 7.8080 / 1 | 5.3412 / 5.3492 / 4 | 8.3418 / 8.3382 / 1 |

Reproduce the checked comparisons from the fixture-check directory with `python3 -B verify24.py | cmp - rounds24f/builds.csv`. The [replay](../verify24.py) verifies pins and compares regenerated ledgers in a temporary directory. Raw logs live under each build's m1 directory. The three pre-timing commits are 2f6739273, 8df19d6d7 and 37f97646d. An integrated build, a full rerun including Silesia, an M3 run and independent review are still outstanding.
