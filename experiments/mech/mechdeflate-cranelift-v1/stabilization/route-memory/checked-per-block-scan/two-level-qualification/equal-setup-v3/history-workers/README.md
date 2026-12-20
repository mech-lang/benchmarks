# History workers on Apple M1

Both equal-setup measurements count. Candidate 6b won 353 of 372 paired rows, versus 349 for candidate 3 and 353 for the original v3 baseline. The joint target remains unmet. The Level 6 full-file change recovered `mr` and `samba` and lost `nci` under both policies. Level 12 recovered `mr` with reuse.

| Level | Setup | Fixtures, 3 → 6b | Full files, 3 → 6b |
| --- | --- | ---: | ---: |
| 6 | Reuse | 69 → 70 of 81 | 10 → 11 of 12 |
| 6 | Fresh | 80 → 80 of 81 | 10 → 11 of 12 |
| 12 | Reuse | 76 → 76 of 81 | 11 → 12 of 12 |
| 12 | Fresh | 81 → 81 of 81 | 12 → 12 of 12 |

[Every full-file comparison](comparison-6b/README.md) includes both levels and lifetimes, median elapsed time in milliseconds, absolute and percentage changes, process CPU and threads. [All deltas](comparison-6b/all.csv) retain the 324 fixture rows, 48 file rows and four changing-length rows. Both the [old run](../results/m1-native3/README.md) and [new run](../results/m1-native6b/README.md) retain the original observations. Independent replay reproduced the new ledger and verdict exactly.

## Floor decisions

The unit counted is a prepared page that failed at least one live floor comparison. Across three matched passes, the count fell from 8,138 / 38,555 (21.1%) to 7,240 / 38,600 (18.8%). Of those pages, 5,249 and 4,198 respectively never passed a pin. Including repeated attempts, 636,987 and 495,445 pins disagreed. Unavailable pin attempts increased from 81,992 to 99,673. Failed fills fell from 55 to zero. See [the complete table](comparison-6b/pages.csv) and the [counting plan](PLAN.md).

The largest shifts in rejection counts were `nci` (+2,079), `mozilla` (−1,113), `mr` (−960) and `samba` (−549). Counters were collected independently of timing. The counts show a change in agreement. Scheduling, the independent runtime link and other code generation changes limit causal attribution. All 72 matched outputs and 36 initial baseline outputs matched the pinned hashes and decoded correctly.

## Call overhead and limits

With setup reused, empty calls fell from 376.5 to 29.5 ns at Level 6 and 151.0 to 28.5 ns at Level 12. The paired libdeflate medians also changed, from 34.3 to 13.8 ns and 16.6 to 13.5 ns. Level 6 eight-literal calls fell from 148.8 to 29.3 ns. Alternating input lengths cost 0.952× and 1.109× the mean fixed-input times at Levels 6 and 12 respectively. The Level 12 change exceeds the 10% allowance.

These are configured diagnostic builds. See the [independent host link, checked objects and checks](build-6b/README.md), [frozen identity](../native6b.json) and [process CPU totals](comparison-6b/totals.csv). The production Mech source did not change. These results apply to the recorded M1 and do not establish performance on another machine or unseen data.
