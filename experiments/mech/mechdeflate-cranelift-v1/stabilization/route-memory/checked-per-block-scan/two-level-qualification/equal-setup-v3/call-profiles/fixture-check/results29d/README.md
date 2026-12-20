# Moving the flag left all 40 slow observations in place

In the [cache-line trial](../BUILD-29d.md) the 40 slow observations matched the [previous 40](../results29c/README.md) individually across lengths, capacities, levels and orders. Their median was 27.99 ns after separation versus 28.04 ns before. Both layouts measured 14.24 ns across all 272 reused short observations and won 140 of them by both methods. Sharing a cache line is unnecessary for the slowdown. There is no case here for retaining the larger allocation.

The [short differences](short.csv) include 544 comparisons under both policies. With reuse Mech slowed on 77 of 272, C on 64. The [raw records](../short24/raw29d/) reproduce the [ledger](../short24/results29d/ledger.csv) and [elapsed and process CPU totals](../short24/results29d/totals.csv). The short panel used one thread per peer. Empty without a prefix took 13.79–13.83 ns for Mech and 12.86 ns for C in this panel.

## Fixtures

Both timing methods agreed on the 324 decisions. Level 6 passed 77/81 with reuse and 81/81 fresh. Level 12 passed 80/81 with reuse and 81/81 fresh. The [counts](counts.csv) include the full default and tuned reference builds. This experiment did not run Silesia. All misses, the changed paired decision and the narrow Level 12 text wins are below. Times are elapsed ns per reused call.

| Level | Input | Mech | C | Mech round wins out of twelve |
|---|---|---:|---:|---:|
| 6 | Empty | 38.17 | 35.73 | 1 |
| 12 | Empty | 17.82 | 17.33 | 3 |
| 6 | Reymont 1 KiB | 12,180.79 | 9,820.58 | 0 |
| 6 | Natural 1 KiB | 12,117.61 | 9,468.40 | 0 |
| 6 | Natural 8 KiB | 53,875.00 | 52,444.50 | 4 |
| 6 | Held-out window 32 KiB | 334,541.50 | 348,667.00 | 11 |
| 12 | Reymont 1 KiB | 52,375.66 | 52,538.31 | 8 |
| 12 | Natural 1 KiB | 52,639.11 | 52,748.66 | 8 |

Level 6 traded an 8 KiB loss for a paired 32 KiB win. Both cases exceed the terminal capacity. The seven short nonempty fixtures each won all twelve rounds. The alternating Level 6 control took 13.92 / 14.32 ns. Relative to 29c, Mech slowed on 143/324 fixture comparisons and C on 161. Against tuned 28 the counts were 12 and 72. The [complete comparison](changes.csv) includes elapsed time, CPU, threads and round counts on both sides.

## Verification

All [425 native tests](../check29d/checks/native.log) passed. The [M1 plan and hashes](https://github.com/mech-lang/benchmarks/commit/ba790878a) preceded timing. The [linked instructions](../check29d/checks/enter29d.s) and [measured cache line](../check29d/checks/cache.txt) confirm the separation. The [raw fixtures](../check29d/m1/raw.txt) and both short orders replayed to identical ledgers with `python3 -B compare_leaf.py 29d check29c` from the parent directory. The [machine pin](../check29d/pin.json) records Apple M1, macOS 27.2.1, Apple clang 17 and rustc 1.96.0-nightly. Relative to f8ee48d4e1 this trial adds 249 and removes 117 runtime lines, adds 333 and removes 114 wrapper lines and adds 149 test lines. Compiler code generation and Mech sources were unchanged.

[Totals](totals.csv) cover 129,480 fixture and control calls per role. Mech used up to four threads. Reuse took 5.077 elapsed / 5.087 process CPU seconds and fresh took 5.104 / 5.114. Single-threaded C took 7.462 / 7.462 with reuse and 7.996 / 7.996 fresh.
