# All full-file comparisons passed on tuned M1, with 18 fixture losses

At [e089ed2305](https://github.com/mech-lang/mech/commit/e089ed2305), the tuned build passed 354 of 372 paired comparisons and the default build passed 117. Both results include both setup policies. The [full report](README.md) gives the four scores per level and all 48 file timings, including the changes from the original baseline and candidate 10. The [complete ledger](all.csv) includes all four changing-length controls. Independent replay of each raw transcript reproduced both the scored ledger and the report byte for byte.

## What changed

* The tuned build now wins nci at Level 6 in both modes. Reuse improved by 29.74 ms to 131.19 ms against 158.46 ms for C. Fresh improved by 32.99 ms to 128.26 ms against 158.16 ms. Reuse consumed 497.25 ms of CPU across four threads, compared with 158.26 ms on the C peer's single thread.
* Two previous wins became losses at Level 6. They were prefix-natural-4096 with reuse and prefix-natural-8192 with fresh setup. Those losses offset the two nci wins. No other pass or fail result changed among the 372 comparisons.
* Mech took longer than in candidate 10 on 43 of the 48 full-file measurements. The paired C code took longer on 45. The [page census](../feedback-12/README.md) isolates the setting's effect on observed rejections. The timing run includes all compiler changes and scheduling variation, so the timing differences cannot be assigned to the predictor alone.
* Across all measured intervals, including the controls, [tuned Mech](totals.csv) used 128.73 s elapsed and 143.92 s process CPU with reuse. Fresh took 128.62 s elapsed and 143.67 s CPU. There were up to three background workers at Level 6. Level 12, the default configuration and both C peers used one thread.
* The measured short stored fixtures through eight bytes at Level 6 and seven bytes at Level 12 took under 50 ns with reuse. C was faster on each of those cases. The [tuned alternating-length test](../../results/m1-native12/README.md) took 0.639 times the mean of the two fixed medians at Level 6 and 1.009 times at Level 12. The empty Level 6 fixture was particularly variable across runs. These tests cover the named inputs and do not constitute an exhaustive sweep of every short length.
* The [120-case size study](../../size-sweep/comparison-11b/changes.md) used the preceding proof build. Its results remain separate from these measurements. No M3 or independent blind run is included.

## Every remaining fixture loss

Elapsed nanoseconds per call, sorted by level and setup. The change is tuned minus candidate 10. Positive changes mean slower execution. Full CPU, thread, C peer and default measurements are in the [ledger](all.csv).

| Level | Setup | Fixture | Mech ns | C ns | Mech change ns |
|---|---|---|---:|---:|---:|
| 6 | reuse | empty | 48.58 | 25.23 | -35.16 |
| 6 | reuse | one-stored | 24.70 | 16.28 | -4.11 |
| 6 | reuse | seven-stored-prefix | 24.21 | 18.72 | -4.60 |
| 6 | reuse | eight-literals | 23.80 | 15.79 | -6.10 |
| 6 | reuse | eight-literals-prefix | 24.54 | 15.87 | -3.82 |
| 6 | reuse | eight-overlap | 23.97 | 15.91 | -4.44 |
| 6 | reuse | 128-biased-dynamic | 6770.10 | 5419.45 | +400.59 |
| 6 | reuse | prefix-natural-1024 | 13086.02 | 10034.94 | +585.34 |
| 6 | reuse | prefix-periodic-1024 | 7644.48 | 7339.37 | +280.24 |
| 6 | reuse | reymont-prefix-1024 | 12939.52 | 10287.65 | +690.85 |
| 6 | reuse | prefix-natural-4096 | 24973.21 | 24565.50 | +1226.14 |
| 6 | reuse | prefix-natural-8192 | 55541.67 | 52916.67 | +3243.00 |
| 6 | fresh | prefix-natural-8192 | 60798.67 | 58118.00 | +5187.67 |
| 12 | reuse | empty | 22.91 | 13.88 | -14.20 |
| 12 | reuse | one-stored | 24.66 | 16.32 | -4.15 |
| 12 | reuse | seven-stored-prefix | 24.17 | 17.99 | -4.76 |
| 12 | reuse | prefix-natural-1024 | 57633.74 | 55812.50 | +3547.71 |
| 12 | reuse | reymont-prefix-1024 | 57428.08 | 55949.60 | +3800.40 |
