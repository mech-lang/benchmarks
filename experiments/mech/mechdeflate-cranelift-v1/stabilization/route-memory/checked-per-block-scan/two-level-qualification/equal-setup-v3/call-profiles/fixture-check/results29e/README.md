# Taking the lease sooner doubled the number of slow short comparisons

The [early claim](../BUILD-29e.md) won 77/81 and 78/81 reused fixtures at Levels 6 and 12 by independent medians. Level 6 fell to 76/81 when both methods count. Both fresh groups passed 81/81. The [reference counts](counts.csv) include default and tuned 17 and 28. This diagnostic stays outside the production branch.

The [linked entry](../check29e/checks/enter29e.s) claims storage at 0x8500 before the projection call at 0x8518. The earlier [29c entry](../check29c/checks/enter29c.s) projected first. In the length panel, empty without a prefix fell to 13.51–13.59 ns for Mech, against 12.86–12.94 for C. At the same time, 80 of 272 reused measurements now exceeded 19 ns, up from 40. Thirty-two were slow in both runs. The new slow group covered inputs of two through seven bytes without a prefix, plus four through seven bytes with a two-byte prefix. Both seven-byte fixture rows lost all twelve rounds.

Only 117/272 panel observations passed both rules with reuse, down from 140. The median Mech / C ratio rose from 0.991 to 1.055 despite the median Mech time falling from 14.24 to 14.16 ns. Mech slowed on 79 short reused comparisons, C on 70. [All changes](short.csv), [raw records](../short24/raw29e/), [case measurements](../short24/results29e/ledger.csv) and [CPU and thread totals](../short24/results29e/totals.csv) include both policies and both orders.

## Fixture losses and changes

Time is median elapsed ns per reused call. Each row lost by at least one measure or changed a decision relative to 29c.

| Level | Input | Mech | C | Mech rounds won out of twelve |
|---|---|---:|---:|---:|
| 6 | Empty | 37.96 | 36.21 | 2 |
| 12 | Empty | 19.04 | 17.33 | 1 |
| 6 | Seven bytes with prefix | 29.66 | 18.23 | 0 |
| 12 | Seven bytes with prefix | 28.65 | 17.70 | 0 |
| 6 | Reymont 1 KiB | 12,161.29 | 9,817.21 | 0 |
| 6 | Natural 1 KiB | 12,382.39 | 9,564.52 | 0 |
| 12 | Natural 1 KiB | 53,299.06 | 52,918.02 | 5 |
| 6 | Natural 4 KiB | 23,571.36 | 23,592.36 | 5 |
| 6 | Held-out window 32 KiB | 333,229.00 | 350,125.00 | 11 |

The 4 KiB comparison lost by a paired median of 17.93 ns. The alternating Level 6 control won twelve rounds at 13.83 / 14.32 ns. Against 29c, Mech slowed on 192/324 fixture comparisons and C on 185. Against tuned 28 the counts were 20 and 72. [All changes](changes.csv) include times, process CPU, threads and rounds for both peers. [Totals](totals.csv) cover 129,480 calls per role including controls. Mech used up to four threads and took 5.038 elapsed / 5.047 CPU seconds with reuse and 5.063 / 5.072 fresh. Single-threaded C took 7.400 / 7.400 and 7.959 / 7.959 respectively.

The [pre-timing commit](https://github.com/mech-lang/benchmarks/commit/e4e062587) includes the [M1 pin](../check29e/pin.json), [425 passing native tests](../check29e/checks/native.log) and [external checks](../check29e/checks/). The host ran macOS 27.2.1, Apple clang 17 and rustc 1.96.0-nightly. Relative to f8ee48d4e1 the complete patch adds 242 and removes 116 runtime lines, adds 333 and removes 114 wrapper lines and adds 154 test lines. Compiler code generation and Mech sources were unchanged. Reproduce [the fixture transcript](../check29e/m1/raw.txt) and length ledgers using `python3 -B compare_leaf.py 29e check29c` from the parent directory. Silesia remains recorded under [28](../../../history-workers/comparison-28/findings.md).
