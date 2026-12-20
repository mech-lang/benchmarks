# The short slowdown follows two lengths together

On M1 the [one-byte regression](../rounds24f/README.md) repeated on **all eight** check24g observations with one input byte and no prefix. It also affected every length from four through seven bytes with no prefix. Across those 40 measurements the reused Mech call took 29.75–30.80 ns. The other 232 took 15.06–16.60 ns. The same 40 groups took 15.75–16.60 ns on check24f and 17.33–18.35 ns on check23d.

Both levels showed the pattern in both directions with exact and spare capacity. Adding one, two or three prefix bytes removed it. This rules out process startup or capacity alone as the explanation. The inputs take different paths through a pair of short copies. The test cannot distinguish branch behavior from instruction layout or the placement of the backing allocation. It did not measure virtual addresses. No length-dependent compiler change follows from the observation.

The [precommitted plan](PLAN.md) and [pinned binaries](pins.txt) used the same Mech program, C peer and v3 caller as the fixture trial. [All 1,632 rows](results/ledger.csv) and [CPU totals](results/totals.csv) include both lifetimes and all losses. The worker validated prefixes and inflated each result before and after timing. Independent replay verified the exact stored bytes for all four roles. These are diagnostics on Apple M1, macOS 27.2.1. They do not replace any qualification.

Reproduce the [raw records](raw/) with `python3 -B probe.py replay raw NEW_FOLDER` and regenerate the tables with `python3 -B show.py NEW_FOLDER`.

## Reuse by input length

The cells show median Mech / C elapsed ns per call, grouped across capacities, run orders and levels. Only Level 6 includes eight bytes.

| Build | Prefix bytes | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| check23d | 0 | 17.07 / 12.21 | 17.92 / 14.63 | 17.70 / 14.18 | 18.05 / 15.89 | 17.44 / 16.40 | 17.80 / 16.95 | 17.54 / 17.09 | 17.78 / 17.56 | 17.88 / 14.59 |
| check23d | 1 | 17.48 / 11.98 | 18.15 / 13.06 | 18.03 / 14.57 | 17.96 / 16.42 | 17.96 / 16.68 | 18.01 / 17.01 | 17.92 / 17.27 | 18.27 / 17.78 | 17.80 / 15.06 |
| check23d | 2 | 17.37 / 12.19 | 17.86 / 14.49 | 18.15 / 13.81 | 17.96 / 15.42 | 17.94 / 15.69 | 17.82 / 16.17 | 17.78 / 16.42 | 18.13 / 16.74 | 17.86 / 14.69 |
| check23d | 3 | 17.25 / 13.94 | 18.17 / 16.38 | 18.21 / 15.44 | 17.94 / 16.99 | 18.15 / 17.56 | 17.97 / 17.80 | 17.90 / 18.35 | 17.78 / 18.23 | 18.07 / 16.44 |
| check24f | 0 | 15.54 / 12.25 | 15.87 / 14.51 | 16.19 / 14.20 | 16.46 / 15.89 | 15.99 / 16.23 | 15.97 / 16.72 | 16.07 / 16.89 | 15.81 / 17.17 | 16.13 / 14.69 |
| check24f | 1 | 15.44 / 11.96 | 16.36 / 13.00 | 16.34 / 14.67 | 16.46 / 16.42 | 16.44 / 16.48 | 16.36 / 16.87 | 16.24 / 17.17 | 16.30 / 17.56 | 16.32 / 14.69 |
| check24f | 2 | 15.50 / 12.21 | 16.36 / 14.61 | 15.95 / 13.55 | 16.30 / 15.36 | 16.60 / 15.64 | 16.70 / 16.17 | 16.26 / 16.13 | 16.44 / 16.70 | 16.19 / 14.73 |
| check24f | 3 | 16.07 / 13.83 | 16.54 / 16.24 | 16.34 / 15.40 | 16.34 / 16.91 | 16.24 / 17.19 | 16.34 / 17.58 | 16.30 / 18.07 | 16.28 / 18.19 | 16.46 / 16.26 |
| check24g | 0 | 15.30 / 12.23 | 30.11 / 14.55 | 15.91 / 14.30 | 15.54 / 15.73 | 30.11 / 16.24 | 30.29 / 16.62 | 30.17 / 17.11 | 30.05 / 17.13 | 15.52 / 14.40 |
| check24g | 1 | 15.50 / 12.02 | 16.07 / 13.06 | 15.85 / 14.59 | 16.07 / 16.32 | 15.71 / 16.52 | 15.60 / 16.78 | 15.77 / 17.23 | 15.56 / 17.44 | 16.01 / 15.06 |
| check24g | 2 | 15.46 / 12.37 | 16.09 / 14.77 | 15.62 / 13.53 | 15.99 / 15.16 | 15.69 / 15.48 | 15.71 / 15.85 | 15.62 / 16.15 | 15.99 / 16.64 | 15.67 / 14.83 |
| check24g | 3 | 15.38 / 13.96 | 16.09 / 16.32 | 16.17 / 15.30 | 16.11 / 17.09 | 16.09 / 17.21 | 15.97 / 17.62 | 16.05 / 17.74 | 16.11 / 18.19 | 16.07 / 16.34 |

## Total timed work

Each cell gives elapsed time / total process CPU in milliseconds across both orders. Each role used one thread and ran 1,671,168 calls.

| Build | Reuse Mech | Reuse C | Fresh Mech | Fresh C |
|---|---:|---:|---:|---:|
| check23d | 30.292 / 31.450 | 26.613 / 27.628 | 115.060 / 115.934 | 6598.476 / 6595.768 |
| check24f | 27.411 / 28.645 | 26.462 / 27.442 | 111.082 / 111.982 | 6588.836 / 6583.750 |
| check24g | 30.238 / 31.493 | 26.408 / 27.376 | 106.308 / 107.223 | 6581.198 / 6578.418 |
