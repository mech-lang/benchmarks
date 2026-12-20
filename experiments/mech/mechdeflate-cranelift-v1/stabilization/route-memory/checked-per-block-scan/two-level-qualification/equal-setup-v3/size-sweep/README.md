# Level 6 mid-size losses concentrate on one source route

The [serial and threaded retest](comparison-11b/changes.md) covers the full 120-case panel. It includes the [joint ledger](comparison-11b/all.csv) and [all measured CPU and elapsed totals](comparison-11b/README.md).

Of the 42 losses with both contexts reused in the original qualification 04 size sweep, 35 occurred on the broad-alphabet path. These are the original B timings. The new evidence is a source-level branch check on **all 120 hash-verified inputs** and paired sampling on two of them.

| Path through the source | Cases | Original wins | Original losses |
|---|---:|---:|---:|
| Reference, broad alphabet | 54 | 19 | 35 |
| Reference, length above 1 MiB | 12 | 10 | 2 |
| Indexed | 49 | 44 | 5 |
| Medium | 5 | 5 | 0 |

At 64 KiB the first 512 bytes have 147 distinct values in x-ray, 89 in mr, 122 in osdb, 132 in mozilla, 184 in sao and 123 in ooffice. All six exceed the source threshold of 80. The other six have 15–52. The [witnesses](routes.csv) also exclude earlier stored, repeated, periodic and sparse branches and rule out eligible uniform islands at each possible starting grid position. See [the pinned source checks](routes.py).

## Where time goes at 64 KiB

| Input | Mech samples | Generated entry | History fill | libdeflate samples | Lazy parser | Block flush |
|---|---:|---:|---:|---:|---:|---:|
| mr | 12,002 | 77.4% | 17.5% | 12,000 | 84.4% | 9.4% |
| x-ray | 12,006 | 77.6% | 15.6% | 12,001 | 83.8% | 12.3% |

The archived compiler report for Level 6 identifies the sampled vector body as the history fill. The symbol suffix 25639 matches the header of fill 277 in epoch history 269. The SHA-256 of the report is `4a31c40abbc1666d248c20020e98ae2f9c9710581ba49bc23d06e3adb2ae5e63`. This identification is specific to the recorded build and is used only for analysis. The generated entry includes inlined operations. These samples alone cannot attribute its cost to any particular operation.

The profiling binary used one codec thread and one sampler on Apple M1, macOS 27.2.1, Apple clang 17 and rustc 1.96.0-nightly. It verified inflation and output stability on every case. The [raw observations](m1-samples-b) are diagnostic. The [initial count-check failure](m1-samples) is preserved. [Plan and commands](PLAN.md) · [exact symbol counts](m1-samples-b/symbols.csv)

The full serial and threaded candidate timing comparison remains open. Neither profiling nor the historical aggregate establishes a new speedup.
