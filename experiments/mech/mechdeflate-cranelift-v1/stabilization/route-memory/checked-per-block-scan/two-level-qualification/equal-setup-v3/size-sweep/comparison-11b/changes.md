# Level 6 size results on Apple M1

With both contexts reused, threaded Mech won **73/120** and serial Mech won **38/120**. With both fresh, the counts were also **73/120** and **38/120**. The [previous qualification](../PLAN-11b.md) won 78 reused and 77 fresh. The timing protocol changed, so this comparison cannot isolate changes caused by the compiler. The [current compiler verification](../../history-workers/proof-11b/README.md) covers the alternate layout and the default build.

Across 960 reused calls, serial Mech took 5.706 s elapsed and 5.703 s of process CPU with one thread. Threaded Mech took 3.938 s elapsed and 8.847 s of process CPU with up to four threads including the caller. Its paired C peer took 4.156 s elapsed and 4.154 s of CPU with one thread. The [full table](README.md) includes both C runs and both fresh comparisons. Both independent replays reproduced the original ledgers byte for byte.

The broad-alphabet path accounted for 39 of 47 threaded reuse losses. All six broad-alphabet cases at 65,536 bytes still lost. This size started no background threads. In the single-thread comparison x-ray took 2.15 times as long as C and mr took 1.97 times as long. The previous [main-thread samples](../README.md) placed over 77% of samples in the generated entry on both files. They did not resolve the individual inlined operations.

## Wins that became losses

All times are median microseconds per call. Previous is qualification 04 B. Positive changes mean slower execution. See [all 240 comparisons](all.csv) for unchanged verdicts, including every speedup and slowdown.

| Setup | File | Bytes | Previous Mech | Previous C | Threaded Mech | Paired C | Mech change |
|---|---|---:|---:|---:|---:|---:|---:|
| fresh | mozilla | 262143 | 2837.81 | 2848.58 | 3100.94 | 3003.17 | 263.12 |
| reuse | mozilla | 262143 | 2831.65 | 2835.38 | 3072.54 | 3024.10 | 240.90 |
| reuse | mozilla | 262144 | 2845.12 | 2852.25 | 3083.02 | 3022.23 | 237.90 |
| fresh | mozilla | 262145 | 2838.75 | 2894.92 | 3288.73 | 3024.54 | 449.98 |
| reuse | mozilla | 262145 | 2831.48 | 2853.48 | 3123.92 | 3069.27 | 292.44 |
| fresh | mr | 1048575 | 9389.73 | 9873.15 | 10648.50 | 10554.25 | 1258.77 |
| reuse | mr | 1048575 | 9372.60 | 9889.15 | 11072.69 | 10550.92 | 1700.08 |
| fresh | nci | 1048577 | 4681.71 | 4875.44 | 6318.46 | 5186.85 | 1636.75 |
| reuse | nci | 1048577 | 4678.77 | 4888.13 | 6387.44 | 5171.67 | 1708.67 |
