# The nine short gaps narrowed without changing their verdicts

| M1 build | Level 6 reuse | Level 6 fresh | Level 12 reuse | Level 12 fresh | Short Mech median | Short C median |
|---|---:|---:|---:|---:|---:|---:|
| Default 17 | 49/81 | 58/81 | 3/81 | 7/81 | 151.77 ns | 15.99 ns |
| Tuned 17 | 72/81 | 81/81 | 76/81 | 81/81 | 24.09 ns | 15.91 ns |
| check18 | 72/81 | 81/81 | 76/81 | 81/81 | 22.46 ns | 15.95 ns |
| check19 | 71/81 | 81/81 | 76/81 | 81/81 | 21.65 ns | 15.91 ns |
| check19b | 69/81 | 80/81 | 76/81 | 81/81 | 20.30 ns | 16.11 ns |

The [range change](../BUILD-19.md) saved 0.81 ns on the short median relative to check18. Avoiding the thread-local resolver when no thread holds a work budget saved a further 1.35 ns. Each of the eight short cases after the first empty input was faster than on tuned 17. The first empty case has been highly variable on both peers and remains in all scores. The following table shows Mech / C in ns per reused call.

| Level | Fixture | Tuned 17 | check18 | check19 | check19b |
|---|---|---:|---:|---:|---:|
| 6 | empty | 22.95 / 13.83 | 48.14 / 36.42 | 22.22 / 14.28 | 42.20 / 25.39 |
| 12 | empty | 22.26 / 13.51 | 22.42 / 13.83 | 21.12 / 13.43 | 19.65 / 13.75 |
| 6 | one-stored | 24.46 / 16.11 | 22.26 / 15.79 | 21.24 / 15.67 | 20.59 / 15.75 |
| 12 | one-stored | 24.33 / 16.03 | 22.42 / 16.07 | 22.01 / 15.91 | 20.51 / 16.20 |
| 6 | seven-stored-prefix | 24.90 / 18.35 | 22.99 / 17.94 | 21.69 / 17.66 | 20.30 / 17.70 |
| 12 | seven-stored-prefix | 24.41 / 17.95 | 22.79 / 17.86 | 21.40 / 17.70 | 20.92 / 18.23 |
| 6 | eight-literals | 23.92 / 15.62 | 22.38 / 15.87 | 21.65 / 15.71 | 19.74 / 16.11 |
| 6 | eight-overlap | 23.72 / 15.71 | 22.46 / 15.95 | 22.22 / 16.07 | 19.78 / 16.03 |
| 6 | eight-literals-prefix | 24.09 / 15.91 | 22.95 / 15.83 | 21.40 / 16.11 | 19.82 / 15.75 |

The joint fixture score fell from 310/324 to 309/324 with check19 and 306/324 with check19b. Compared with tuned 17, check19 lost Level 6 prefix-natural-8192 reused. The Mech median rose from 54.78 to 57.83 µs while C fell from 57.10 to 54.57 µs. Check19b also lost that case, both lifetimes of Level 6 prefix-natural-131072 and reused Level 6 prefix-natural-262144. No case changed from fail to pass. The longer calls take the ordinary adapter. These observations alone do not identify the cause of each regression. Neither change is adopted.

[Every time and change](all.csv) includes the four separate alternating controls, both lifetime policies, elapsed and process CPU and maximum threads. Positive differences from tuned 17 mean slower calls. Of 324 fixture rows, check19 was slower on 146 for Mech and 139 for C. Check19b was slower on 174 for Mech and 145 for C. The [totals](totals.csv) cover 129,480 calls per role. Both trials used up to four threads on Mech and one on C. The [check19](../check19/m1/) and [check19b](../check19b/m1/) raw transcripts reproduced both ledgers byte for byte in independent replay directories.

Both trials used the Apple M1 with macOS 27.2.1, Apple Clang 17.0.0 and Rust 1.96.0-nightly ec818fda3, as recorded in the [pin](../check19b/pin.json). The [range and budget tests](../BUILD-19.md) passed. The [last full equal-setup results](../../../history-workers/comparison-17/findings.md) remain the qualifying evidence for Silesia. These diagnostic hosts have only fixture measurements.
