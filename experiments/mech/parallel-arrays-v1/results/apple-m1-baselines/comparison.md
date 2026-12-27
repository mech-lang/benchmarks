# Optimized CPU baselines on Apple M1

Of the 13 main comparisons, 11 passed output validation. The baseline was
faster in all 11. With ordered floating-point arithmetic in C,
Mech was faster on all three N-body sizes.

Each speed is mean Mech seconds divided by mean baseline seconds.
**Mech = 1.000×** in every row. Higher is faster. Each time is the
mean of 2 full calls per implementation. These are exploratory measurements.
The [method](README.md) covers input matching and the M1 port.
The [CSV](comparison.csv) retains unrounded times and speeds.

Rows marked **timing only** ended at different positions with fast math.
See the ordered C results below for matching N-body trajectories.

| Dataset | Workers | Baseline | Mech (s) | Baseline (s) | Mech | Baseline speed | Check |
|---|---:|---|---:|---:|---:|---:|---|
| [N-body 1k](nbody.json) | 4 | OpenMP C | 34.8076 | 27.3322 | 1.000× | **1.274×** | timing only |
| [N-body 10k](nbody.json) | 4 | OpenMP C | 30.1769 | 23.9148 | 1.000× | **1.262×** | timing only |
| [N-body 100k](nbody.json) | 4 | OpenMP C | 30.3895 | 23.5989 | 1.000× | **1.288×** | within tolerance |
| [MultiGrid A](grid-mech.json) | 1 | NAS Fortran | 5.0888 | 0.3817 | 1.000× | **13.331×** | residual |
| [MultiGrid B](grid-mech.json) | 1 | NAS Fortran | 25.2725 | 1.6612 | 1.000× | **15.213×** | residual |
| [MultiGrid C](grid-mech.json) | 1 | NAS Fortran | 297.4316 | 16.1511 | 1.000× | **18.416×** | residual |
| [Attention 16384 × 64](attention.json) | 1 | Tiled C (NEON) | 2.1527 | 1.3701 | 1.000× | **1.571×** | within tolerance |
| [Attention 32768 × 64](attention.json) | 1 | Tiled C (NEON) | 8.4963 | 5.6004 | 1.000× | **1.517×** | within tolerance |
| [Attention 16384 × 128](attention.json) | 1 | Tiled C (NEON) | 2.9754 | 2.2707 | 1.000× | **1.310×** | within tolerance |
| [Attention 8192 × 128](attention.json) | 1 | Tiled C (NEON) | 0.7367 | 0.5479 | 1.000× | **1.344×** | within tolerance |
| [Quickhull circle](hull-mech.json) | 1 | PBBS C++ | 8.2927 | 2.7822 | 1.000× | **2.981×** | exact indices |
| [Quickhull rectangle](hull-mech.json) | 1 | PBBS C++ | 5.3281 | 1.8798 | 1.000× | **2.834×** | exact indices |
| [Quickhull quadratic](hull-mech.json) | 1 | PBBS C++ | 110.1185 | 25.5583 | 1.000× | **4.309×** | exact indices |

## N-body with ordered floating-point arithmetic

The same C source was also built with `-O3 -fno-math-errno -ffp-contract=off`.
These rows use the same Mech calls as above.

| Dataset | Workers | Baseline | Mech (s) | Baseline (s) | Mech | Baseline speed | Check |
|---|---:|---|---:|---:|---:|---:|---|
| [N-body 1k](nbody.json) | 4 | OpenMP C | 34.8076 | 44.0791 | 1.000× | **0.790×** | exact |
| [N-body 10k](nbody.json) | 4 | OpenMP C | 30.1769 | 41.2670 | 1.000× | **0.731×** | exact |
| [N-body 100k](nbody.json) | 4 | OpenMP C | 30.3895 | 41.0978 | 1.000× | **0.739×** | exact |
