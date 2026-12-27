# Parallel array benchmark

[Interactive chart](index.html) · [Methods](README.md) · [Apple M1 data](local.csv) · [Full paper data](paper.csv) · [Other M1 programs](languages.csv)

## Mech on Apple M1

**Above 1× means Mech was faster.** Divide the native mean in seconds by the Mech mean. The earlier column holds the previous native mean fixed. A dash means there is no matching control. Timing-only rows fail the output check and do not count as wins.

### One worker

| Input | Native program | Mech s | Native s | Mech speedup | Earlier | Calls each | Output |
|---|---|---:|---:|---:|---:|---:|---|
| N-body 1k | OpenMP C | 77.6514 | 84.5145 | 1.088× | — | 1 | timing only |
| N-body 10k | OpenMP C | 76.3224 | 85.5994 | 1.122× | — | 1 | timing only |
| N-body 100k | OpenMP C | 76.2416 | 86.0333 | **1.128×** | — | 1 | within tolerance |
| MultiGrid A | NAS Fortran | 0.3610 | 0.3780 | **1.047×** | 1.058× | 10 | residual |
| MultiGrid B | NAS Fortran | 1.6161 | 1.6592 | **1.027×** | 1.028× | 14 | residual |
| MultiGrid C | NAS Fortran | 15.6634 | 21.6225 | **1.380×** | 1.031× | 6 | residual |
| Attention 16,384 × 64 | Tiled C (NEON) | 1.2803 | 1.3685 | **1.069×** | 1.070× | 4 | within tolerance |
| Attention 32,768 × 64 | Tiled C (NEON) | 5.1022 | 5.5369 | **1.085×** | 1.098× | 4 | within tolerance |
| Attention 16,384 × 128 | Tiled C (NEON) | 1.9965 | 2.2504 | **1.127×** | 1.137× | 4 | within tolerance |
| Attention 8,192 × 128 | Tiled C (NEON) | 0.4980 | 0.5477 | **1.100×** | 1.100× | 4 | within tolerance |
| Quickhull circle | PBBS C++ | 1.8409 | 2.3473 | **1.275×** | 1.511× | 4 | exact indices |
| Quickhull rectangle | PBBS C++ | 1.2856 | 1.5122 | **1.176×** | 1.462× | 4 | exact indices |
| Quickhull quadratic | PBBS C++ | 22.6948 | 26.0026 | **1.146×** | 1.126× | 4 | exact indices |

### Four workers

| Input | Native program | Mech s | Native s | Mech speedup | Earlier | Calls each | Output |
|---|---|---:|---:|---:|---:|---:|---|
| N-body 1k | OpenMP C | 24.6631 | 28.0219 | 1.136× | 1.108× | 2 | timing only |
| N-body 10k | OpenMP C | 21.8708 | 23.9488 | 1.095× | 1.093× | 2 | timing only |
| N-body 100k | OpenMP C | 21.0186 | 23.4098 | **1.114×** | 1.123× | 2 | within tolerance |

### Strict C, one worker

| Input | Native program | Mech s | Native s | Mech speedup | Earlier | Calls each | Output |
|---|---|---:|---:|---:|---:|---:|---|
| N-body 1k | OpenMP C | 77.6514 | 150.5691 | **1.939×** | — | 1 | exact |
| N-body 10k | OpenMP C | 76.3224 | 150.9448 | **1.978×** | — | 1 | exact |
| N-body 100k | OpenMP C | 76.2416 | 151.5172 | **1.987×** | — | 1 | exact |

### Strict C, four workers

| Input | Native program | Mech s | Native s | Mech speedup | Earlier | Calls each | Output |
|---|---|---:|---:|---:|---:|---:|---|
| N-body 1k | OpenMP C | 24.6631 | 44.1087 | **1.788×** | 1.787× | 2 | exact |
| N-body 10k | OpenMP C | 21.8708 | 41.1950 | **1.884×** | 1.887× | 2 | exact |
| N-body 100k | OpenMP C | 21.0186 | 41.0693 | **1.954×** | 1.955× | 2 | exact |

## Full published results

These are the [Appendix A means](https://doi.org/10.1016/j.jpdc.2026.105375). Higher GFLOP/s and lower seconds are better. Bold language means match or exceed the baseline on the same target. A dash means no result was reported. Quickhull has no GPU baseline. Neither study machine has Mech measurements.

### EPYC, 1 core

| Input | Unit | Baseline | Accelerate | APL | DaCe | Futhark | SaC |
|---|---|---:|---:|---:|---:|---:|---:|
| N-body 1k | GFLOP/s | 18.94 | 18.59 | 1.43 | **19.07** | **19.24** | **19.32** |
| N-body 10k | GFLOP/s | 19.03 | **19.53** | 1.47 | **19.11** | **19.26** | **19.36** |
| N-body 100k | GFLOP/s | 18.86 | **19.54** | 1.42 | **19.02** | **19.19** | **19.37** |
| MultiGrid A | GFLOP/s | 7.02 | 1.51 | 0.51 | 3.07 | 1.22 | 5.33 |
| MultiGrid B | GFLOP/s | 7.45 | 1.72 | 0.53 | 3.39 | 1.38 | 6.44 |
| MultiGrid C | GFLOP/s | 6.67 | 1.14 | 0.49 | 2.82 | 1.39 | 5.33 |
| Attention 16,384 × 64 | GFLOP/s | 75.14 | 21.63 | 15.08 | **79.55** | 3.06 | 24.36 |
| Attention 32,768 × 64 | GFLOP/s | 75.35 | 19.48 | 14.47 | **80.06** | 3.38 | 23.63 |
| Attention 16,384 × 128 | GFLOP/s | 67.95 | 24.41 | 23.78 | **83.45** | 2.47 | 23.30 |
| Attention 8,192 × 128 | GFLOP/s | 73.53 | 25.76 | 25.83 | **88.73** | 2.70 | 25.89 |
| Quickhull circle | s | 3.14 | 6.98 | 20.88 | — | 6.55 | **2.16** |
| Quickhull rectangle | s | 2.35 | 4.19 | 13.85 | — | 4.78 | **1.95** |
| Quickhull quadratic | s | 27.11 | 78.49 | 113.90 | — | 36.33 | **7.17** |

### EPYC, 32 cores

| Input | Unit | Baseline | Accelerate | APL | DaCe | Futhark | SaC |
|---|---|---:|---:|---:|---:|---:|---:|
| N-body 1k | GFLOP/s | 199.40 | 7.03 | — | 198.73 | 133.51 | 126.87 |
| N-body 10k | GFLOP/s | 559.25 | 264.48 | — | 546.12 | 535.19 | 558.51 |
| N-body 100k | GFLOP/s | 584.32 | 557.76 | — | **595.21** | **599.53** | **596.71** |
| MultiGrid A | GFLOP/s | 77.25 | 6.63 | — | 25.83 | 14.71 | 46.50 |
| MultiGrid B | GFLOP/s | 88.30 | 7.95 | — | 38.83 | 24.83 | 56.33 |
| MultiGrid C | GFLOP/s | 44.77 | 13.68 | — | 34.01 | 23.60 | 40.37 |
| Attention 16,384 × 64 | GFLOP/s | 2274.31 | 150.08 | — | **2312.34** | 83.61 | 569.17 |
| Attention 32,768 × 64 | GFLOP/s | 2159.39 | 182.46 | — | **2325.31** | 82.29 | 572.81 |
| Attention 16,384 × 128 | GFLOP/s | 2041.28 | 266.01 | — | **2394.63** | 68.09 | 545.64 |
| Attention 8,192 × 128 | GFLOP/s | 2192.89 | 210.28 | — | **2536.08** | 74.23 | 541.93 |
| Quickhull circle | s | 0.20 | 3.49 | — | — | 1.39 | — |
| Quickhull rectangle | s | 0.11 | 2.65 | — | — | 1.28 | — |
| Quickhull quadratic | s | 2.95 | 24.15 | — | — | 4.10 | — |

### A30 GPU

| Input | Unit | Baseline | Accelerate | APL | DaCe | Futhark | SaC |
|---|---|---:|---:|---:|---:|---:|---:|
| N-body 1k | GFLOP/s | 448.84 | 12.77 | 36.20 | 116.81 | **574.31** | 37.60 |
| N-body 10k | GFLOP/s | 690.55 | 237.47 | 40.43 | **972.25** | **1020.83** | 222.09 |
| N-body 100k | GFLOP/s | 1407.11 | 245.73 | 48.38 | **1640.29** | **1663.41** | 264.40 |
| MultiGrid A | GFLOP/s | 146.01 | 23.93 | 11.19 | 120.05 | **224.05** | — |
| MultiGrid B | GFLOP/s | 221.87 | 24.93 | 11.25 | 130.92 | **232.44** | — |
| MultiGrid C | GFLOP/s | 223.21 | 79.26 | 8.85 | 215.99 | **233.15** | — |
| Attention 16,384 × 64 | GFLOP/s | 5916.54 | 11.49 | 293.30 | 4147.15 | 3574.49 | — |
| Attention 32,768 × 64 | GFLOP/s | 6579.51 | 9.60 | 333.03 | 4740.95 | 3605.73 | — |
| Attention 16,384 × 128 | GFLOP/s | 6116.32 | 15.36 | 604.56 | 5276.28 | 4315.29 | — |
| Attention 8,192 × 128 | GFLOP/s | 5436.95 | 17.50 | 559.73 | 4656.77 | 4498.21 | — |
| Quickhull circle | s | — | 0.65 | 1.23 | — | 0.06 | — |
| Quickhull rectangle | s | — | 0.14 | 0.66 | — | 0.04 | — |
| Quickhull quadratic | s | — | 4.48 | 7.57 | — | 0.54 | — |

## Other Apple M1 programs

These times are in seconds. The four-worker signed-mass runs use the [earlier M1 language tests](../apple-m1-qualification/nbody-m1.md). They use different initial conditions and integration rules from the OpenMP C rows above.

### Four workers, signed masses

| Input | Mech | Futhark | DaCe | SaC | Accelerate |
|---|---:|---:|---:|---:|---:|
| N-body 1k | 32.6987 | 40.6649 | 99.5463 | 40.2685 | 44.0845 |
| N-body 10k | 28.5681 | 40.2212 | 94.4380 | 38.5201 | 37.4111 |
| N-body 100k | 28.7412 | 39.8053 | 609.6014 | 38.8276 | 36.9474 |

### One worker, native inputs

| Input | Mech | Futhark | DaCe |
|---|---:|---:|---:|
| MultiGrid A | 0.3610 | 1.1400 | — |
| MultiGrid B | 1.6161 | 5.1833 | — |
| MultiGrid C | 15.6634 | — | — |
| Attention 16,384 × 64 | 1.2803 | 22.3551 | 1.6131 |
| Attention 32,768 × 64 | 5.1022 | 94.9298 | 6.5205 |
| Attention 16,384 × 128 | 1.9965 | 52.7194 | 2.4052 |
| Attention 8,192 × 128 | 0.4980 | 11.9199 | 0.5985 |
| Quickhull circle | 1.8409 | 51.4840 | — |
| Quickhull rectangle | 1.2856 | 46.6610 | — |
| Quickhull quadratic | 22.6948 | — | — |
