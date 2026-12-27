# Published speeds relative to Futhark

Futhark = 1.000× on each dataset and machine. Higher is faster.
A dash means the paper gives no measurement. Mech has a separate
[Apple M1 comparison](mech.md). The figures here use the [Appendix A
means](../../appendix.csv) from the [paper](https://doi.org/10.1016/j.jpdc.2026.105375).

## One CPU core

| Dataset | Accelerate | APL | DaCe | Futhark | SaC |
|---|---:|---:|---:|---:|---:|
| nbody 1k | 0.966× | 0.074× | 0.991× | 1.000× | 1.004× |
| nbody 10k | 1.014× | 0.076× | 0.992× | 1.000× | 1.005× |
| nbody 100k | 1.018× | 0.074× | 0.991× | 1.000× | 1.009× |
| mg A | 1.238× | 0.418× | 2.516× | 1.000× | 4.369× |
| mg B | 1.246× | 0.384× | 2.457× | 1.000× | 4.667× |
| mg C | 0.820× | 0.353× | 2.029× | 1.000× | 3.835× |
| attention 16384-64 | 7.069× | 4.928× | 25.997× | 1.000× | 7.961× |
| attention 32768-64 | 5.763× | 4.281× | 23.686× | 1.000× | 6.991× |
| attention 16384-128 | 9.883× | 9.628× | 33.785× | 1.000× | 9.433× |
| attention 8192-128 | 9.541× | 9.567× | 32.863× | 1.000× | 9.589× |
| quickhull circle | 0.938× | 0.314× | — | 1.000× | 3.032× |
| quickhull rectangle | 1.141× | 0.345× | — | 1.000× | 2.451× |
| quickhull quadratic | 0.463× | 0.319× | — | 1.000× | 5.067× |

## 32 CPU cores

| Dataset | Accelerate | APL | DaCe | Futhark | SaC |
|---|---:|---:|---:|---:|---:|
| nbody 1k | 0.053× | — | 1.489× | 1.000× | 0.950× |
| nbody 10k | 0.494× | — | 1.020× | 1.000× | 1.044× |
| nbody 100k | 0.930× | — | 0.993× | 1.000× | 0.995× |
| mg A | 0.451× | — | 1.756× | 1.000× | 3.161× |
| mg B | 0.320× | — | 1.564× | 1.000× | 2.269× |
| mg C | 0.580× | — | 1.441× | 1.000× | 1.711× |
| attention 16384-64 | 1.795× | — | 27.656× | 1.000× | 6.807× |
| attention 32768-64 | 2.217× | — | 28.258× | 1.000× | 6.961× |
| attention 16384-128 | 3.907× | — | 35.169× | 1.000× | 8.014× |
| attention 8192-128 | 2.833× | — | 34.165× | 1.000× | 7.301× |
| quickhull circle | 0.398× | — | — | 1.000× | — |
| quickhull rectangle | 0.483× | — | — | 1.000× | — |
| quickhull quadratic | 0.170× | — | — | 1.000× | — |

## A30 GPU

| Dataset | Accelerate | APL | DaCe | Futhark | SaC |
|---|---:|---:|---:|---:|---:|
| nbody 1k | 0.022× | 0.063× | 0.203× | 1.000× | 0.065× |
| nbody 10k | 0.233× | 0.040× | 0.952× | 1.000× | 0.218× |
| nbody 100k | 0.148× | 0.029× | 0.986× | 1.000× | 0.159× |
| mg A | 0.107× | 0.050× | 0.536× | 1.000× | — |
| mg B | 0.107× | 0.048× | 0.563× | 1.000× | — |
| mg C | 0.340× | 0.038× | 0.926× | 1.000× | — |
| attention 16384-64 | 0.003× | 0.082× | 1.160× | 1.000× | — |
| attention 32768-64 | 0.003× | 0.092× | 1.315× | 1.000× | — |
| attention 16384-128 | 0.004× | 0.140× | 1.223× | 1.000× | — |
| attention 8192-128 | 0.004× | 0.124× | 1.035× | 1.000× | — |
| quickhull circle | 0.092× | 0.049× | — | 1.000× | — |
| quickhull rectangle | 0.286× | 0.061× | — | 1.000× | — |
| quickhull quadratic | 0.121× | 0.071× | — | 1.000× | — |
