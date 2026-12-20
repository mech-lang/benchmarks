# M1 results under both setup policies

| Level | Setup | Panel | Baseline | Previous | Default | Tuned |
|---|---|---|---:|---:|---:|---:|
| 6 | reuse | fixtures | 69/81 | 69/81 | 49/81 | 71/81 |
| 6 | reuse | silesia | 12/12 | 12/12 | 0/12 | 12/12 |
| 6 | fresh | fixtures | 79/81 | 80/81 | 58/81 | 81/81 |
| 6 | fresh | silesia | 12/12 | 12/12 | 0/12 | 12/12 |
| 12 | reuse | fixtures | 76/81 | 76/81 | 3/81 | 76/81 |
| 12 | reuse | silesia | 12/12 | 12/12 | 0/12 | 12/12 |
| 12 | fresh | fixtures | 81/81 | 81/81 | 7/81 | 81/81 |
| 12 | fresh | silesia | 12/12 | 12/12 | 0/12 | 12/12 |

Previous is the preceding tuned full run. Default and tuned use the current compiler. Tuned passed **357/372** comparisons and default passed **117/372**. The joint gate requires all 372. [Every time and change](all.csv) includes per-call elapsed time, process CPU and thread counts for both peers. [The full-file tables](README.md) report all 48 paired comparisons. Scheduling, code layout and the paired C timings can change between runs.

## Changes since the preceding tuned run

| Panel | Gained | Lost | Mech slower | C slower | Comparisons |
|---|---:|---:|---:|---:|---:|
| fixtures | 3 | 0 | 98 | 171 | 324 |
| silesia | 0 | 0 | 1 | 4 | 48 |

Each row below changed its verdict or still trails C. All numbers are elapsed ns per call. A positive change means that peer ran more slowly.

| Level | Setup | Case | Result | Previous Mech | Current Mech | Change | Current C | C change |
|---|---|---|---|---:|---:|---:|---:|---:|
| 6 | fresh | prefix-natural-8192 | gained | 60,798.67 | 58,632.00 | -2,166.67 | 64,250.00 | 6,132.00 |
| 6 | reuse | empty | behind | 48.58 | 22.79 | -25.80 | 13.51 | -11.72 |
| 6 | reuse | one-stored | behind | 24.70 | 24.25 | -0.45 | 15.79 | -0.49 |
| 6 | reuse | seven-stored-prefix | behind | 24.21 | 24.21 | 0.00 | 17.90 | -0.81 |
| 6 | reuse | eight-literals | behind | 23.80 | 24.58 | 0.77 | 16.03 | 0.24 |
| 6 | reuse | eight-literals-prefix | behind | 24.54 | 24.17 | -0.37 | 15.79 | -0.08 |
| 6 | reuse | eight-overlap | behind | 23.97 | 24.50 | 0.53 | 15.87 | -0.04 |
| 6 | reuse | 128-biased-dynamic | behind | 6,770.10 | 5,493.93 | -1,276.17 | 5,307.25 | -112.20 |
| 6 | reuse | prefix-natural-1024 | behind | 13,086.02 | 12,898.52 | -187.50 | 10,081.32 | 46.39 |
| 6 | reuse | prefix-periodic-1024 | gained | 7,644.48 | 6,834.68 | -809.81 | 7,227.82 | -111.55 |
| 6 | reuse | reymont-prefix-1024 | behind | 12,939.52 | 12,932.13 | -7.39 | 10,034.29 | -253.35 |
| 6 | reuse | prefix-natural-4096 | behind | 24,973.21 | 26,253.00 | 1,279.79 | 25,369.00 | 803.50 |
| 6 | reuse | prefix-natural-8192 | gained | 55,541.67 | 55,909.83 | 368.17 | 57,729.00 | 4,812.33 |
| 12 | reuse | empty | behind | 22.91 | 22.66 | -0.24 | 13.83 | -0.04 |
| 12 | reuse | one-stored | behind | 24.66 | 24.50 | -0.16 | 16.03 | -0.28 |
| 12 | reuse | seven-stored-prefix | behind | 24.17 | 24.86 | 0.69 | 17.66 | -0.33 |
| 12 | reuse | prefix-natural-1024 | behind | 57,633.74 | 56,963.73 | -670.02 | 56,195.56 | 383.06 |
| 12 | reuse | reymont-prefix-1024 | behind | 57,428.08 | 57,426.76 | -1.32 | 56,137.10 | 187.50 |

## Total measured time including controls

Totals sum the raw measured intervals for each role. Maximum threads is the largest observed batch average, counting the caller and workers. CPU includes all workers.

| Build | Peer | Setup | Calls | Elapsed s | Process CPU s | Maximum threads |
|---|---|---|---:|---:|---:|---:|
| tuned | Mech | reuse | 129576 | 122.194 | 136.465 | 4 |
| tuned | Mech | fresh | 129576 | 122.229 | 136.555 | 4 |
| tuned | libdeflate | reuse | 129576 | 149.948 | 149.935 | 1 |
| tuned | libdeflate | fresh | 129576 | 150.526 | 150.512 | 1 |
| default | Mech | reuse | 129576 | 249.833 | 249.826 | 1 |
| default | Mech | fresh | 129576 | 249.823 | 249.816 | 1 |
| default | libdeflate | reuse | 129576 | 149.072 | 149.069 | 1 |
| default | libdeflate | fresh | 129576 | 149.635 | 149.629 | 1 |

## Alternating input length

Ratio of the alternating reused median to the mean of the fixed empty and eight-literal medians. The alternating case uses the larger capacity. The same two fixed cases enter the fixture score. The controls have separate rows.

| Level | Default Mech | Default C | Tuned Mech | Tuned C |
|---|---:|---:|---:|---:|
| 6 | 1.627× | 0.604× | 0.935× | 0.970× |
| 12 | 0.885× | 0.887× | 0.924× | 1.007× |
