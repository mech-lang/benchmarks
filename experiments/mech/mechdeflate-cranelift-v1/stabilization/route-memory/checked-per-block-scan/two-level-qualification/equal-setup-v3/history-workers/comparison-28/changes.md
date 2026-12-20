# M1 results under both setup policies

| Level | Setup | Panel | Baseline | Previous | Default | Tuned |
|---|---|---|---:|---:|---:|---:|
| 6 | reuse | fixtures | 69/81 | 72/81 | 49/81 | 72/81 |
| 6 | reuse | silesia | 12/12 | 12/12 | 0/12 | 12/12 |
| 6 | fresh | fixtures | 79/81 | 81/81 | 58/81 | 81/81 |
| 6 | fresh | silesia | 12/12 | 12/12 | 0/12 | 12/12 |
| 12 | reuse | fixtures | 76/81 | 76/81 | 3/81 | 76/81 |
| 12 | reuse | silesia | 12/12 | 12/12 | 0/12 | 12/12 |
| 12 | fresh | fixtures | 81/81 | 81/81 | 6/81 | 81/81 |
| 12 | fresh | silesia | 12/12 | 12/12 | 0/12 | 12/12 |

Previous is the preceding tuned full run. Default and tuned use the current compiler. Tuned passed **358/372** comparisons and default passed **116/372**. The joint gate requires all 372. [Every time and change](all.csv) includes per-call elapsed time, process CPU and thread counts for both peers. [The full-file tables](README.md) report all 48 paired comparisons. Scheduling, code layout and the paired C timings can change between runs.

## Changes since the preceding tuned run

| Panel | Gained | Lost | Mech slower | C slower | Comparisons |
|---|---:|---:|---:|---:|---:|
| fixtures | 0 | 0 | 207 | 192 | 324 |
| silesia | 0 | 0 | 12 | 8 | 48 |

Each row below changed its verdict or still trails C. All numbers are elapsed ns per call. A positive change means that peer ran more slowly.

| Level | Setup | Case | Result | Previous Mech | Current Mech | Change | Current C | C change |
|---|---|---|---|---:|---:|---:|---:|---:|
| 6 | reuse | empty | behind | 22.95 | 50.70 | 27.75 | 36.91 | 23.07 |
| 6 | reuse | one-stored | behind | 24.46 | 24.17 | -0.29 | 16.11 | -0.00 |
| 6 | reuse | seven-stored-prefix | behind | 24.90 | 24.09 | -0.81 | 17.66 | -0.69 |
| 6 | reuse | eight-literals | behind | 23.92 | 24.46 | 0.53 | 16.07 | 0.45 |
| 6 | reuse | eight-literals-prefix | behind | 24.09 | 24.54 | 0.45 | 15.91 | -0.00 |
| 6 | reuse | eight-overlap | behind | 23.72 | 24.94 | 1.22 | 16.40 | 0.69 |
| 6 | reuse | prefix-natural-1024 | behind | 12,740.60 | 12,877.02 | 136.42 | 10,020.82 | -110.90 |
| 6 | reuse | reymont-prefix-1024 | behind | 12,762.10 | 12,883.74 | 121.65 | 10,085.35 | -42.34 |
| 6 | reuse | prefix-natural-4096 | behind | 24,752.93 | 24,967.29 | 214.36 | 24,422.64 | 113.14 |
| 12 | reuse | empty | behind | 22.26 | 22.99 | 0.73 | 13.71 | 0.20 |
| 12 | reuse | one-stored | behind | 24.33 | 23.93 | -0.41 | 15.83 | -0.20 |
| 12 | reuse | seven-stored-prefix | behind | 24.41 | 24.46 | 0.04 | 17.78 | -0.16 |
| 12 | reuse | prefix-natural-1024 | behind | 57,220.42 | 56,279.56 | -940.85 | 55,628.35 | -545.71 |
| 12 | reuse | reymont-prefix-1024 | behind | 57,183.47 | 57,044.35 | -139.11 | 56,220.42 | 290.32 |

## Total measured time including controls

Totals sum the raw measured intervals for each role. Maximum threads is the largest observed batch average, counting the caller and workers. CPU includes all workers.

| Build | Peer | Setup | Calls | Elapsed s | Process CPU s | Maximum threads |
|---|---|---|---:|---:|---:|---:|
| tuned | Mech | reuse | 129576 | 126.546 | 141.604 | 4 |
| tuned | Mech | fresh | 129576 | 126.050 | 140.988 | 4 |
| tuned | libdeflate | reuse | 129576 | 154.677 | 154.597 | 1 |
| tuned | libdeflate | fresh | 129576 | 154.672 | 154.583 | 1 |
| default | Mech | reuse | 129576 | 251.015 | 250.747 | 1 |
| default | Mech | fresh | 129576 | 251.582 | 251.276 | 1 |
| default | libdeflate | reuse | 129576 | 149.747 | 149.674 | 1 |
| default | libdeflate | fresh | 129576 | 150.895 | 150.682 | 1 |

## Alternating input length

Ratio of the alternating reused median to the mean of the fixed empty and eight-literal medians. The alternating case uses the larger capacity. The same two fixed cases enter the fixture score. The controls have separate rows.

| Level | Default Mech | Default C | Tuned Mech | Tuned C |
|---|---:|---:|---:|---:|
| 6 | 1.532× | 0.870× | 0.609× | 0.559× |
| 12 | 0.895× | 0.774× | 0.933× | 0.953× |
