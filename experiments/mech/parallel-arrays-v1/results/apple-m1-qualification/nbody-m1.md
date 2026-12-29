# Full N-body on Apple M1

**Mech = 1.000×** at each size. Divide Mech time by the other time.
Higher is faster. Each call computes 100 billion ordered interactions.
Full measurements use four CPU workers on this M1. No paper timing enters a ratio.
A dash means no validated full run in this configuration.

[Download the local CSV](nbody-m1.csv) · [Methods and validation](README.md) · [Other local timings](mech.md)

## Speed relative to Mech

| Implementation | 1,000 × 100,000 | 10,000 × 1,000 | 100,000 × 10 |
|---|---:|---:|---:|
| Mech | [1.000×](array-1000.json) | [1.000×](array-10000.json) | [1.000×](array-100000.json) |
| Futhark | [0.804×](array-1000.json) | [0.710×](array-10000.json) | [0.722×](array-100000.json) |
| DaCe | [0.328×](dace.json) | [0.303×](dace.json) | [0.047×](dace.json) |
| SaC | [0.812×](sac.json) | [0.742×](sac.json) | [0.740×](sac.json) |
| Accelerate | [0.742×](accelerate.json) | [0.764×](accelerate.json) | [0.778×](accelerate.json) |
| GNU APL | — | — | — |

## Elapsed seconds

| Implementation | 1,000 × 100,000 | 10,000 × 1,000 | 100,000 × 10 |
|---|---:|---:|---:|
| Mech | [32.699](array-1000.json) | [28.568](array-10000.json) | [28.741](array-100000.json) |
| Futhark | [40.665](array-1000.json) | [40.221](array-10000.json) | [39.805](array-100000.json) |
| DaCe | [99.546](dace.json) | [94.438](dace.json) | [609.601](dace.json) |
| SaC | [40.268](sac.json) | [38.520](sac.json) | [38.828](sac.json) |
| Accelerate | [44.085](accelerate.json) | [37.411](accelerate.json) | [36.947](accelerate.json) |
| GNU APL | — | — | — |

## Nominal GFLOP/s

| Implementation | 1,000 × 100,000 | 10,000 × 1,000 | 100,000 × 10 |
|---|---:|---:|---:|
| Mech | [58.14](array-1000.json) | [66.51](array-10000.json) | [66.11](array-100000.json) |
| Futhark | [46.75](array-1000.json) | [47.24](array-10000.json) | [47.73](array-100000.json) |
| DaCe | [19.10](dace.json) | [20.12](dace.json) | [3.12](dace.json) |
| SaC | [47.21](sac.json) | [49.33](sac.json) | [48.93](sac.json) |
| Accelerate | [43.13](accelerate.json) | [50.79](accelerate.json) | [51.42](accelerate.json) |
| GNU APL | — | — | — |

Scores divide mean Mech seconds by mean seconds for each implementation.
The CSV gives the number of calls and source files for each result.
SaC, Accelerate and DaCe use one call per full input. Timing excludes compilation and result checks.
GNU APL uses one interpreter worker. It has no four-worker result in this experiment.
The [CPU adapters](../../m1/README.md) align the initial conditions and update order.
The [study](https://doi.org/10.1016/j.jpdc.2026.105375) counts (19N² + 12N) × steps operations.
These local CPU runs cannot establish GPU portability.

## One-worker control, 1,000 bodies for three steps

This short run checks the same input and output across implementations.
It includes only three million interactions. No control is extrapolated to full size.
Each ratio uses mean elapsed times from this section only.

| Implementation | Calls | Mean ms | Speed relative to Mech |
|---|---:|---:|---:|
| [Mech](array-control.json) | 35 | 3.836 | 1.0000× |
| [Futhark](array-control.json) | 35 | 4.439 | 0.8642× |
| [DaCe](dace-control.json) | 7 | 11.219 | 0.3419× |
| [SaC](sac-control.json) | 7 | 4.336 | 0.8846× |
| [Accelerate](accelerate-control.json) | 7 | 4.224 | 0.9080× |
| [GNU APL](apl-control.json) | 7 | 486.420 | 0.0079× |
