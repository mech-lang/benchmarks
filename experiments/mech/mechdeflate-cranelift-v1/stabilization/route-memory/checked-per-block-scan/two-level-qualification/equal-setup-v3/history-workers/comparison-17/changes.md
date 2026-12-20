# M1 results under both setup policies

| Level | Setup | Panel | Baseline | Previous | Default | Tuned |
|---|---|---|---:|---:|---:|---:|
| 6 | reuse | fixtures | 69/81 | 71/81 | 49/81 | 72/81 |
| 6 | reuse | silesia | 12/12 | 12/12 | 0/12 | 12/12 |
| 6 | fresh | fixtures | 79/81 | 81/81 | 58/81 | 81/81 |
| 6 | fresh | silesia | 12/12 | 12/12 | 0/12 | 12/12 |
| 12 | reuse | fixtures | 76/81 | 76/81 | 3/81 | 76/81 |
| 12 | reuse | silesia | 12/12 | 12/12 | 0/12 | 12/12 |
| 12 | fresh | fixtures | 81/81 | 81/81 | 7/81 | 81/81 |
| 12 | fresh | silesia | 12/12 | 12/12 | 0/12 | 12/12 |

Previous is the preceding tuned full run. Default and tuned use the current compiler. Tuned passed **358/372** comparisons and default passed **117/372**. The joint gate requires all 372. [Every time and change](all.csv) includes per-call elapsed time, process CPU and thread counts for both peers. [The full-file tables](README.md) report all 48 paired comparisons. Scheduling, code layout and the paired C timings can change between runs.

## Changes since the preceding tuned run

| Panel | Gained | Lost | Mech slower | C slower | Comparisons |
|---|---:|---:|---:|---:|---:|
| fixtures | 1 | 0 | 105 | 157 | 324 |
| silesia | 0 | 0 | 45 | 44 | 48 |

Each row below changed its verdict or still trails C. All numbers are elapsed ns per call. A positive change means that peer ran more slowly.

| Level | Setup | Case | Result | Previous Mech | Current Mech | Change | Current C | C change |
|---|---|---|---|---:|---:|---:|---:|---:|
| 6 | reuse | empty | behind | 22.79 | 22.95 | 0.16 | 13.83 | 0.33 |
| 6 | reuse | one-stored | behind | 24.25 | 24.46 | 0.20 | 16.11 | 0.33 |
| 6 | reuse | seven-stored-prefix | behind | 24.21 | 24.90 | 0.69 | 18.35 | 0.45 |
| 6 | reuse | eight-literals | behind | 24.58 | 23.92 | -0.65 | 15.62 | -0.41 |
| 6 | reuse | eight-literals-prefix | behind | 24.17 | 24.09 | -0.08 | 15.91 | 0.12 |
| 6 | reuse | eight-overlap | behind | 24.50 | 23.72 | -0.77 | 15.71 | -0.16 |
| 6 | reuse | 128-biased-dynamic | gained | 5,493.93 | 5,069.96 | -423.96 | 5,509.68 | 202.43 |
| 6 | reuse | prefix-natural-1024 | behind | 12,898.52 | 12,740.60 | -157.92 | 10,131.73 | 50.40 |
| 6 | reuse | reymont-prefix-1024 | behind | 12,932.13 | 12,762.10 | -170.03 | 10,127.69 | 93.40 |
| 6 | reuse | prefix-natural-4096 | behind | 26,253.00 | 24,752.93 | -1,500.07 | 24,309.50 | -1,059.50 |
| 12 | reuse | empty | behind | 22.66 | 22.26 | -0.41 | 13.51 | -0.33 |
| 12 | reuse | one-stored | behind | 24.50 | 24.33 | -0.16 | 16.03 | 0.00 |
| 12 | reuse | seven-stored-prefix | behind | 24.86 | 24.41 | -0.45 | 17.95 | 0.29 |
| 12 | reuse | prefix-natural-1024 | behind | 56,963.73 | 57,220.42 | 256.69 | 56,174.06 | -21.50 |
| 12 | reuse | reymont-prefix-1024 | behind | 57,426.76 | 57,183.47 | -243.29 | 55,930.10 | -207.00 |

## Total measured time including controls

Totals sum the raw measured intervals for each role. Maximum threads is the largest observed batch average, counting the caller and workers. CPU includes all workers.

| Build | Peer | Setup | Calls | Elapsed s | Process CPU s | Maximum threads |
|---|---|---|---:|---:|---:|---:|
| tuned | Mech | reuse | 129576 | 128.595 | 143.711 | 4 |
| tuned | Mech | fresh | 129576 | 128.701 | 143.769 | 4 |
| tuned | libdeflate | reuse | 129576 | 157.722 | 157.623 | 1 |
| tuned | libdeflate | fresh | 129576 | 158.430 | 158.320 | 1 |
| default | Mech | reuse | 129576 | 251.443 | 251.418 | 1 |
| default | Mech | fresh | 129576 | 251.656 | 251.635 | 1 |
| default | libdeflate | reuse | 129576 | 149.895 | 149.883 | 1 |
| default | libdeflate | fresh | 129576 | 150.358 | 150.344 | 1 |

## Alternating input length

Ratio of the alternating reused median to the mean of the fixed empty and eight-literal medians. The alternating case uses the larger capacity. The same two fixed cases enter the fixture score. The controls have separate rows.

| Level | Default Mech | Default C | Tuned Mech | Tuned C |
|---|---:|---:|---:|---:|
| 6 | 2.538× | 0.956× | 1.019× | 1.075× |
| 12 | 1.045× | 1.022× | 0.986× | 0.985× |
