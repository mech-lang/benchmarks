# A faster private write moved the slowdown to 40 other comparisons

The [29c plan](../BUILD-29c.md) tested a complete word write in private padded storage. The M1 scores improved to **78/81 at Level 6 and 80/81 at Level 12 under reuse** by separate medians. Level 6 lost the 32 KiB held-out window by paired rounds, leaving 77/81 and 80/81 when both measures count. Both fresh runs passed 81/81. [All reference counts](counts.csv) include default and tuned 17 and 28. These are fixture results only.

## Where the time moved

The four regressions in [29b](../results29b/README.md) involved an eight-byte input and three-byte prefix. All four fell from 28.16–28.24 ns to 14.32 ns. But 40 other observations took 27.75–30.19 ns, up from 14.32–14.89. These involved lengths four through seven with no prefix, and three bytes in each span. The slower combinations repeated in both orders and at both exact and spare capacity.

[On the short panel](../short24/results29c/ledger.csv) Mech won 140/272 reused comparisons by both measures, down from 156. The median Mech time fell from 14.59 to 14.24 ns. The median Mech / C ratio rose from 0.98 to 0.991. Mech slowed on 46 rows and C on 118. [All 544 differences](short.csv) include both setup policies, both peers, time, CPU, threads, and paired verdicts. [Short totals](../short24/results29c/totals.csv) cover both orders. All used a single thread.

## Fixture losses and changed results

Each time is elapsed ns per reused call. The final column counts the twelve rounds.

| Level | Input | Mech | C | Median paired difference | Mech round wins |
|---|---|---:|---:|---:|---:|
| 6 | Empty | 40.85 | 36.13 | +4.64 | 0 |
| 12 | Empty | 19.45 | 18.15 | +1.42 | 0 |
| 6 | Reymont 1 KiB | 12,135.74 | 9,437.50 | +2,691.52 | 0 |
| 6 | Natural 1 KiB | 12,355.52 | 9,997.32 | +2,359.53 | 0 |
| 12 | Reymont 1 KiB | 52,217.06 | 52,584.02 | −381.05 | 11 |
| 12 | Natural 1 KiB | 53,318.56 | 53,480.53 | −90.74 | 7 |
| 6 | Held-out window 32 KiB | 347,542.00 | 347,687.50 | +1,208.00 | 3 |

The two Level 12 text comparisons passed after both lost in 29b. These longer calls cannot use the private word store. The seven nonempty short fixtures passed all twelve rounds. The alternating Level 6 control took 13.92 / 14.32 ns and won all twelve rounds. The separate order panel still found a consistent empty loss of about 0.94 ns at both levels. The original empty observations stand.

Relative to 29b, Mech slowed on 128/324 fixture comparisons and C on 149. Relative to tuned 28 the respective counts were 16 and 76. [Every change](changes.csv) and [all totals](totals.csv) include CPU and thread counts. Across 129,480 fixture and control calls per role, Mech took 5.047 elapsed / 5.056 process CPU seconds with reuse and 5.086 / 5.095 fresh, up to four threads. Single-threaded C took 7.461 / 7.462 with reuse and 8.011 / 8.011 fresh.

## Checks

[424 native tests](../check29c/checks/native.log) passed, including 14,904 width, start and count combinations and refusals when short by one byte. The [external checks](../check29c/checks/) cover lifetime, ABI, limits and concurrency. The full patch relative to f8ee48d4e1 adds 238 and removes 116 runtime lines, adds 333 and removes 114 wrapper lines and adds 131 test lines. Compiler code generation and Mech sources are unchanged.

The [plan and build](https://github.com/mech-lang/benchmarks/commit/f2018b8f9) were committed before timing on Apple M1 with macOS 27.2.1, Apple clang 17 and rustc 1.96.0-nightly. The [fixtures](../check29c/m1/raw.txt) and [short cases](../short24/raw29c/) replayed exactly using `python3 -B compare_leaf.py 29c check29b` from the parent directory. This experimental transfer and write strategy stays outside the [full reference](../../../history-workers/comparison-28/findings.md).
