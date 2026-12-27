# Single-source performance portability

See [Mech relative to Futhark](mech.md) and [the five published languages](published-relative.md)
for comparisons with Futhark set to 1.000×.

For each dataset, take the lower of the 32-core and GPU speeds relative to their
respective optimized baselines. Both must clear the cutoff with the same source.
The ten opportunities are three N-body, three MultiGrid and four attention cases.
Quickhull contributes three CPU cases to the individual target counts below.

The [paper](https://doi.org/10.1016/j.jpdc.2026.105375) supplies the [Appendix A
means](../../appendix.csv). This analysis uses the 32-core EPYC and A30 results.
A dash means no eligible paired measurements. Counts are demonstrated successes
out of ten opportunities. Missing measurements have no numerical speed.
Local Apple M1 trials appear in the [run report](README.md) separately.

| Language | Measured pairs | ≥80% | ≥100% | >100% |
|---|---:|---:|---:|---:|
| Mech | 0/10 | — | — | — |
| Accelerate | 10/10 | 0 | 0 | 0 |
| APL | 0/10 | — | — | — |
| DaCe | 3/10 | 0 | 0 | 0 |
| Futhark | 10/10 | 2 | 1 | 1 |
| SaC | 3/10 | 0 | 0 | 0 |

## Individual targets

Each cell gives successes at ≥80% divided by available measurements.
A dash indicates zero measurements on that target.

| Language | 1 core | 32 cores | GPU | All targets |
|---|---:|---:|---:|---:|
| Mech | — | — | — | — |
| Accelerate | 3/13 | 1/13 | 0/10 | 4/36 |
| APL | 0/13 | — | 0/10 | 0/23 |
| DaCe | 7/10 | 7/10 | 6/10 | 20/30 |
| Futhark | 3/13 | 2/13 | 7/10 | 12/36 |
| SaC | 7/13 | 3/10 | 0/3 | 10/26 |

## Dataset detail

Each entry is the weaker of the two speeds, as a percentage of baseline.
The [full CSV](scores.csv) also contains each individual target, including
Quickhull. The CSV uses ratios, so 1 means parity. Runtime ratios for
Quickhull invert elapsed seconds. Other rows divide throughput by baseline.

| Dataset | Mech | Accelerate | APL | DaCe | Futhark | SaC |
|---|---:|---:|---:|---:|---:|---:|
| nbody 1k | — | 2.85% | — | — | 66.96% | 8.38% |
| nbody 10k | — | 34.39% | — | — | 95.70% | 32.16% |
| nbody 100k | — | 17.46% | — | — | 102.60% | 18.79% |
| mg A | — | 8.58% | — | 33.44% | 19.04% | — |
| mg B | — | 9.00% | — | 43.98% | 28.12% | — |
| mg C | — | 30.56% | — | 75.97% | 52.71% | — |
| attention 16384-64 | — | 0.19% | — | — | 3.68% | — |
| attention 32768-64 | — | 0.15% | — | — | 3.81% | — |
| attention 16384-128 | — | 0.25% | — | — | 3.34% | — |
| attention 8192-128 | — | 0.32% | — | — | 3.39% | — |

## Allowing different CPU and GPU programs

DaCe uses separate programs for N-body and attention. Only its results change.

| Language | Measured pairs | ≥80% | ≥100% | >100% |
|---|---:|---:|---:|---:|
| DaCe | 10/10 | 4 | 1 | 1 |
