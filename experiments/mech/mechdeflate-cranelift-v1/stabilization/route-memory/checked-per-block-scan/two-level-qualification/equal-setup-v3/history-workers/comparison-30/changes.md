# M1 results under both setup policies

| Level | Setup | Panel | Baseline | Previous | Default | Tuned |
|---|---|---|---:|---:|---:|---:|
| 6 | reuse | fixtures | 69/81 | 72/81 | 49/81 | 71/81 |
| 6 | reuse | silesia | 12/12 | 12/12 | 0/12 | 12/12 |
| 6 | fresh | fixtures | 79/81 | 81/81 | 58/81 | 80/81 |
| 6 | fresh | silesia | 12/12 | 12/12 | 0/12 | 12/12 |
| 12 | reuse | fixtures | 76/81 | 76/81 | 3/81 | 77/81 |
| 12 | reuse | silesia | 12/12 | 12/12 | 0/12 | 12/12 |
| 12 | fresh | fixtures | 81/81 | 81/81 | 6/81 | 81/81 |
| 12 | fresh | silesia | 12/12 | 12/12 | 0/12 | 12/12 |

Previous is the preceding tuned full run. Default and tuned use the current compiler. Tuned passed **357/372** comparisons and default passed **116/372**. The joint gate requires all 372. [Every time and change](all.csv) includes per-call elapsed time, process CPU and thread counts for both peers. [The full-file tables](README.md) report all 48 paired comparisons. Scheduling, code layout and the paired C timings can change between runs.

## Changes since the preceding tuned run

| Panel | Gained | Lost | Mech slower | C slower | Comparisons |
|---|---:|---:|---:|---:|---:|
| fixtures | 1 | 2 | 9 | 11 | 324 |
| silesia | 0 | 0 | 7 | 8 | 48 |

Each row below changed its verdict or still trails C. All numbers are elapsed ns per call. A positive change means that peer ran more slowly.

| Level | Setup | Case | Result | Previous Mech | Current Mech | Change | Current C | C change |
|---|---|---|---|---:|---:|---:|---:|---:|
| 6 | fresh | prefix-natural-8192 | lost | 59,159.67 | 56,007.17 | -3,152.50 | 55,840.17 | -7,979.33 |
| 6 | reuse | empty | behind | 50.70 | 21.08 | -29.62 | 12.94 | -23.97 |
| 6 | reuse | one-stored | behind | 24.17 | 22.30 | -1.87 | 15.10 | -1.02 |
| 6 | reuse | seven-stored-prefix | behind | 24.09 | 22.62 | -1.47 | 17.01 | -0.65 |
| 6 | reuse | eight-literals | behind | 24.46 | 22.38 | -2.08 | 15.06 | -1.02 |
| 6 | reuse | eight-literals-prefix | behind | 24.54 | 22.30 | -2.24 | 15.14 | -0.77 |
| 6 | reuse | eight-overlap | behind | 24.94 | 22.38 | -2.56 | 15.14 | -1.26 |
| 6 | reuse | prefix-natural-1024 | behind | 12,877.02 | 12,129.71 | -747.31 | 9,480.50 | -540.32 |
| 6 | reuse | reymont-prefix-1024 | behind | 12,883.74 | 12,112.90 | -770.84 | 9,504.69 | -580.66 |
| 6 | reuse | prefix-natural-4096 | behind | 24,967.29 | 23,678.57 | -1,288.71 | 22,741.14 | -1,681.50 |
| 6 | reuse | prefix-natural-8192 | lost | 55,076.50 | 53,625.00 | -1,451.50 | 51,007.00 | -7,291.50 |
| 12 | reuse | empty | behind | 22.99 | 21.16 | -1.83 | 12.94 | -0.77 |
| 12 | reuse | one-stored | behind | 23.93 | 22.38 | -1.55 | 15.06 | -0.77 |
| 12 | reuse | seven-stored-prefix | behind | 24.46 | 22.58 | -1.87 | 17.01 | -0.77 |
| 12 | reuse | prefix-natural-1024 | gained | 56,279.56 | 52,581.98 | -3,697.58 | 52,606.85 | -3,021.50 |
| 12 | reuse | reymont-prefix-1024 | behind | 57,044.35 | 53,071.90 | -3,972.45 | 52,586.02 | -3,634.40 |

## Total measured time including controls

Totals sum the raw measured intervals for each role. Maximum threads is the largest observed batch average, counting the caller and workers. CPU includes all workers.

| Build | Peer | Setup | Calls | Elapsed s | Process CPU s | Maximum threads |
|---|---|---|---:|---:|---:|---:|
| tuned | Mech | reuse | 129576 | 121.739 | 135.323 | 4 |
| tuned | Mech | fresh | 129576 | 121.638 | 135.230 | 4 |
| tuned | libdeflate | reuse | 129576 | 149.187 | 149.181 | 1 |
| tuned | libdeflate | fresh | 129576 | 149.680 | 149.676 | 1 |
| default | Mech | reuse | 129576 | 249.788 | 249.774 | 1 |
| default | Mech | fresh | 129576 | 249.785 | 249.779 | 1 |
| default | libdeflate | reuse | 129576 | 149.357 | 149.354 | 1 |
| default | libdeflate | fresh | 129576 | 149.842 | 149.840 | 1 |

## Alternating input length

Ratio of the alternating reused median to the mean of the fixed empty and eight-literal medians. The alternating case uses the larger capacity. The same two fixed cases enter the fixture score. The controls have separate rows.

| Level | Default Mech | Default C | Tuned Mech | Tuned C |
|---|---:|---:|---:|---:|
| 6 | 2.725× | 1.023× | 1.000× | 1.023× |
| 12 | 0.789× | 0.740× | 0.723× | 0.842× |
