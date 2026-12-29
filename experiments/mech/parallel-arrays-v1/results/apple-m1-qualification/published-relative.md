# Published measurements

These are the paper's original units for the EPYC CPU and A30 GPU.
There is no Mech run on those machines. [Local M1 speeds](nbody-m1.md)
use only measurements from this computer, with Mech at 1.000×.
A dash means the paper gives no measurement. See [Appendix A](../../appendix.csv)
of the [paper](https://doi.org/10.1016/j.jpdc.2026.105375).

## One CPU core

| Dataset | Unit | Accelerate | APL | DaCe | Futhark | SaC |
|---|---|---:|---:|---:|---:|---:|
| nbody 1k | GFLOP/s | 18.59 | 1.43 | 19.07 | 19.24 | 19.32 |
| nbody 10k | GFLOP/s | 19.53 | 1.47 | 19.11 | 19.26 | 19.36 |
| nbody 100k | GFLOP/s | 19.54 | 1.42 | 19.02 | 19.19 | 19.37 |
| mg A | GFLOP/s | 1.51 | 0.51 | 3.07 | 1.22 | 5.33 |
| mg B | GFLOP/s | 1.72 | 0.53 | 3.39 | 1.38 | 6.44 |
| mg C | GFLOP/s | 1.14 | 0.49 | 2.82 | 1.39 | 5.33 |
| attention 16384-64 | GFLOP/s | 21.63 | 15.08 | 79.55 | 3.06 | 24.36 |
| attention 32768-64 | GFLOP/s | 19.48 | 14.47 | 80.06 | 3.38 | 23.63 |
| attention 16384-128 | GFLOP/s | 24.41 | 23.78 | 83.45 | 2.47 | 23.30 |
| attention 8192-128 | GFLOP/s | 25.76 | 25.83 | 88.73 | 2.70 | 25.89 |
| quickhull circle | s | 6.98 | 20.88 | — | 6.55 | 2.16 |
| quickhull rectangle | s | 4.19 | 13.85 | — | 4.78 | 1.95 |
| quickhull quadratic | s | 78.49 | 113.90 | — | 36.33 | 7.17 |

## 32 CPU cores

| Dataset | Unit | Accelerate | APL | DaCe | Futhark | SaC |
|---|---|---:|---:|---:|---:|---:|
| nbody 1k | GFLOP/s | 7.03 | — | 198.73 | 133.51 | 126.87 |
| nbody 10k | GFLOP/s | 264.48 | — | 546.12 | 535.19 | 558.51 |
| nbody 100k | GFLOP/s | 557.76 | — | 595.21 | 599.53 | 596.71 |
| mg A | GFLOP/s | 6.63 | — | 25.83 | 14.71 | 46.50 |
| mg B | GFLOP/s | 7.95 | — | 38.83 | 24.83 | 56.33 |
| mg C | GFLOP/s | 13.68 | — | 34.01 | 23.60 | 40.37 |
| attention 16384-64 | GFLOP/s | 150.08 | — | 2312.34 | 83.61 | 569.17 |
| attention 32768-64 | GFLOP/s | 182.46 | — | 2325.31 | 82.29 | 572.81 |
| attention 16384-128 | GFLOP/s | 266.01 | — | 2394.63 | 68.09 | 545.64 |
| attention 8192-128 | GFLOP/s | 210.28 | — | 2536.08 | 74.23 | 541.93 |
| quickhull circle | s | 3.49 | — | — | 1.39 | — |
| quickhull rectangle | s | 2.65 | — | — | 1.28 | — |
| quickhull quadratic | s | 24.15 | — | — | 4.10 | — |

## A30 GPU

| Dataset | Unit | Accelerate | APL | DaCe | Futhark | SaC |
|---|---|---:|---:|---:|---:|---:|
| nbody 1k | GFLOP/s | 12.77 | 36.20 | 116.81 | 574.31 | 37.60 |
| nbody 10k | GFLOP/s | 237.47 | 40.43 | 972.25 | 1020.83 | 222.09 |
| nbody 100k | GFLOP/s | 245.73 | 48.38 | 1640.29 | 1663.41 | 264.40 |
| mg A | GFLOP/s | 23.93 | 11.19 | 120.05 | 224.05 | — |
| mg B | GFLOP/s | 24.93 | 11.25 | 130.92 | 232.44 | — |
| mg C | GFLOP/s | 79.26 | 8.85 | 215.99 | 233.15 | — |
| attention 16384-64 | GFLOP/s | 11.49 | 293.30 | 4147.15 | 3574.49 | — |
| attention 32768-64 | GFLOP/s | 9.60 | 333.03 | 4740.95 | 3605.73 | — |
| attention 16384-128 | GFLOP/s | 15.36 | 604.56 | 5276.28 | 4315.29 | — |
| attention 8192-128 | GFLOP/s | 17.50 | 559.73 | 4656.77 | 4498.21 | — |
| quickhull circle | s | 0.65 | 1.23 | — | 0.06 | — |
| quickhull rectangle | s | 0.14 | 0.66 | — | 0.04 | — |
| quickhull quadratic | s | 4.48 | 7.57 | — | 0.54 | — |
