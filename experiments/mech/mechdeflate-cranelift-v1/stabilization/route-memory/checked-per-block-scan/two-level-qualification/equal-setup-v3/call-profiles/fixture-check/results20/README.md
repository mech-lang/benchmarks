# Neither ordered reduction option recovered the Level 12 text losses

All three configurations ran on Apple M1 with macOS 27.2.1, Apple Clang 17 and Rust 1.96.0-nightly ec818fda3. [The plan](../BUILD-20.md) records the options, rejected builds and profiles removed. No program, limit, peer or Level 6 object changed.

| Build | L6 reuse | L6 fresh | L12 reuse | L12 fresh | Slower Mech / C rows than tuned 17 |
|---|---:|---:|---:|---:|---:|
| Default 17 | 49/81 | 58/81 | 3/81 | 7/81 | 324 / 172 |
| Tuned 17 | 72/81 | 81/81 | 76/81 | 81/81 | — |
| Control without two phase profiles | 72/81 | 81/81 | 75/81 | 80/81 | 188 / 158 |
| Pack at exit | 72/81 | 81/81 | 75/81 | 79/81 | 203 / 184 |
| Initial reverse load from end | 71/81 | 81/81 | 75/81 | 80/81 | 182 / 159 |

The table below shows Mech / C in µs. Both text cases carry the same bytes. The initial reverse load from the end improved the reused Mech times by 0.47 and 0.51 µs against the control. Both remained slower than tuned 17. Across the 162 Level 12 comparisons this option took longer than the control on 78 rows for Mech and 76 for C. Packing at exit took longer on 106 and 94 respectively.

| L12 fixture | Policy | Tuned 17 | Control | Pack at exit | Load from end |
|---|---|---:|---:|---:|---:|
| reymont-prefix-1024 | reuse | 57.18 / 55.93 | 59.11 / 56.40 | 59.32 / 55.46 | 58.64 / 55.94 |
| reymont-prefix-1024 | fresh | 57.39 / 60.79 | 59.04 / 60.89 | 59.10 / 60.48 | 59.10 / 60.43 |
| prefix-natural-1024 | reuse | 57.22 / 56.17 | 58.64 / 56.14 | 61.14 / 57.43 | 58.13 / 56.27 |
| prefix-natural-1024 | fresh | 57.12 / 60.62 | 59.00 / 60.83 | 62.12 / 62.06 | 58.84 / 60.34 |
| 16384-distribution-change | reuse | 481.40 / 490.58 | 503.25 / 491.02 | 519.81 / 485.04 | 521.92 / 489.56 |
| 16384-distribution-change | fresh | 483.83 / 502.67 | 523.08 / 503.71 | 526.92 / 501.60 | 519.10 / 510.40 |

All three lost both 16,384-byte distribution-change comparisons at Level 12. Packing at exit also lost fresh prefix-natural-1024. The end-load trial lost reused heldout-window-32767 at Level 6, 367.69 versus 366.02 µs. There were no new wins. Keep the existing settings.

[Every row and time change](all.csv) includes the four alternating controls, elapsed times, process CPU, thread counts and all changes from tuned 17. Positive changes mean slower calls. [Totals](totals.csv) cover 129,480 calls per role and up to four Mech threads and one C thread. The [control](../check20-original/m1/), [packing](../check20-winner/m1/) and [reverse](../check20-end/m1/) raw transcripts produced byte-identical ledgers on independent replays. These are fixture trials only. The [full M1 panel](../../../history-workers/comparison-17/findings.md) is unchanged.
