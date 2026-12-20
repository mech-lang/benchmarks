# The second reduction closed most of the 128-byte gap

| M1 build | Level 6 reuse | Level 6 fresh | Level 12 reuse | Level 12 fresh |
|---|---:|---:|---:|---:|
| Default 12 | 49/81 | 58/81 | 3/81 | 7/81 |
| Tuned 12 | 69/81 | 80/81 | 76/81 | 81/81 |
| check15 | 71/81 | 80/81 | 76/81 | 81/81 |
| check16 | 70/81 | 81/81 | 76/81 | 81/81 |

The [new proof](../BUILD-16.md) extends vector reduction to the upper bits of a third row. The 128-byte reused call improved by 1,338.7 ns (19.8%) from tuned 12, including 547.0 ns from check15. It still lost by 40.6 ns (0.75%). The 1,024-byte periodic input gained 863.6 ns from tuned 12, including 493.3 ns from check15. This case now beats C by 543 ns. Both paths use one thread.

## Level 6 target inputs and all changes in pass status

All times in nanoseconds per call. Outcomes refer to check15 → check16.

| Case | Setup | check15 | check16 | C in check16 | Outcome |
|---|---|---:|---:|---:|---|
| 128-biased-dynamic | reuse | 5978.3 | 5431.3 | 5390.7 | still behind |
| 128-biased-dynamic | fresh | 6501.5 | 5980.4 | 9182.7 | still ahead |
| prefix-periodic-1024 | reuse | 7274.2 | 6780.9 | 7323.9 | still ahead |
| prefix-periodic-1024 | fresh | 7676.8 | 7211.0 | 11145.2 | still ahead |
| heldout-window-32767 | reuse | 366958.0 | 365666.5 | 369041.5 | gained |
| heldout-window-32767 | fresh | 369354.0 | 360083.5 | 373521.5 | gained |
| prefix-natural-4096 | reuse | 24619.0 | 24922.6 | 24660.6 | lost |
| prefix-natural-8192 | reuse | 53993.2 | 58159.7 | 56562.5 | lost |

The reused held-out case still took 8,417 ns longer than tuned 12. The C peer also slowed. With reuse, the natural and Reymont 1,024-byte text cases trailed C by 2.48 and 2.60 µs at Level 6 and by 1.23 and 1.27 µs at Level 12. The nine short stored fixtures measured 22.8–24.8 ns and all nine still lost. Together with the remaining 128-byte and two larger text losses that leaves 16 losses in 324 fixture comparisons. Every fresh comparison passed. This check contains no full files.

[All times, CPU, thread counts and changes](all.csv) cover every comparison and four alternating-length controls. Mech took longer on 94 fixtures than tuned 12 and on 127 than check15. The equivalent C counts were 154 and 180. On 129,480 calls per peer and setup, [Mech totals](totals.csv) were 5.309 s elapsed and 5.318 s CPU with reuse, 5.340 s and 5.349 s fresh. Level 6 used up to four threads. Level 12 and C used one. The [raw transcript](../check16/m1/raw.txt) replayed byte for byte to the same ledger. The two reference settings are from [the earlier full runs](../../../history-workers/comparison-12/README.md).

[The non-compression test](../check16/checks/probe16.log) generated both source and decoded-bytecode objects for shifts 13, 9 and 1. For each form, the first two admitted the new recurrence, and the last retained the general loop because of the worst-case sum. All six objects matched the independent host across 37 lengths each, including the expected overflow on length 33. This ran with the release compiler libraries and a direct rustc link to the same runtime. The package builder's separate admission for an isolated numeric loop still requires a certified payload span.

Reproduce the table data from the parent directory with `python3 -B compare.py NEW check15 check16`.
