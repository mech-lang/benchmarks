# Changing the ownership mechanism did not win a short fixture

| M1 build | Level 6 reuse | Level 6 fresh | Level 12 reuse | Level 12 fresh | Short Mech median | Short C median |
|---|---:|---:|---:|---:|---:|---:|
| Default 12 | 49/81 | 58/81 | 3/81 | 7/81 | 151.37 ns | 15.87 ns |
| Tuned 12 | 69/81 | 80/81 | 76/81 | 81/81 | 24.21 ns | 16.28 ns |
| check13 | 68/81 | 81/81 | 76/81 | 81/81 | 23.68 ns | 15.87 ns |
| check13b | 69/81 | 80/81 | 76/81 | 81/81 | 22.99 ns | 15.75 ns |
| check14 | 69/81 | 81/81 | 76/81 | 81/81 | 22.66 ns | 16.11 ns |

Each short median is over nine reused fixture times, six through eight bytes at Level 6 and three through seven bytes at Level 12. All nine still lost on every development build. The Level 6 empty case was unusually variable. With check14 it took 44.76 ns versus 36.21 ns for C. The other eight Mech times ranged from 21.97 to 23.40 ns.

The [first two changes](../BUILD-13.md) move validated port order to setup and keep the initial debit scalar. Inlining that path in check13b reduced the short median by 1.22 ns from tuned 12. Combining lifetime and exclusivity in [check14](../BUILD-14.md) reduced the median by another 0.33 ns. This is insufficient evidence to replace Arc with custom deallocation. The extra tests apply to either implementation. Both [the Arc version](../check13b/checks/lease.txt) and [the one-bit version](../check14/checks/lease.txt) passed the C lifetime test. All [375 focused Rust tests](../check14/checks/rust.log) passed on the one-bit version.

Changes from tuned 12 across all 324 fixture comparisons include the following.

* check13 gained prefix-natural-8192 fresh and lost prefix-natural-16384 reused, both at Level 6. Mech took longer on 153 rows and C on 155.
* check13b had the same pass set. Mech took longer on 124 rows and C on 143.
* check14 gained prefix-natural-4096 reused and prefix-natural-8192 fresh. It lost prefix-natural-16384 reused. These Level 6 rows use the ordinary adapter and do not exercise the new lease. Mech took longer on 155 rows and C on 175.

[All 328 rows](all.csv) include the four changing-length controls, both peers' elapsed and process CPU medians, thread counts, pass flags and all changes in nanoseconds from tuned 12. Positive changes mean slower calls. [Totals](totals.csv) sum all recorded intervals, including controls. Each build ran 129,480 calls per peer and policy. Tuned Mech used up to four threads, default Mech and C one. The [pins](../check14/pin.json) identify Apple M1, macOS 27.2.1, Apple Clang 17 and the March 3 Rust nightly. Each raw transcript replayed to an identical ledger.

These development checks cover fixtures only, linked against candidate 12 program objects. They carry no new full-file qualification. The default and tuned reference rows come from [the earlier full runs](../../../history-workers/comparison-12/README.md). Regenerate the comparison from the parent directory with `python3 -B compare.py NEW check13 check13b check14`.
