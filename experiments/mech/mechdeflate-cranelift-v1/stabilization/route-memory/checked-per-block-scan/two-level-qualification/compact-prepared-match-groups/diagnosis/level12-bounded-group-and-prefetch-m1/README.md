# Checked vector group and prefetch measurements on M1

These runs use the same C11 entry and pinned comparator as the published archive. Each row records one timed call per actor, with exact bytes verified against the frozen reference and an independent raw Deflate decoder.

The published archive, SHA-256 `af328169fa9ede9fa22b7942eedf2c8db297627606254c6eb2c871c417b87c85`, scored 81/81 at both levels in each warmed fixture traversal, 12/12 on Level 6 Silesia and 11/12 on Level 12 Silesia.

| Build | File | Mech (ms) | libdeflate (ms) | Mech / libdeflate |
| --- | --- | ---: | ---: | ---: |
| Earlier matcher with four register spill slots | mr | 2277.609 | 2268.593 | 1.00397× |
| Earlier matcher with four register spill slots | sao | 365.467 | 385.190 | 0.94880× |
| Earlier matcher with four register spill slots | x-ray | 346.236 | 345.548 | 1.00199× |
| Earlier matcher with four register spill slots | xml | 989.575 | 1218.817 | 0.81191× |
| Larger checked vector group | mr | 2314.968 | 2369.780 | 0.97687× |
| Larger checked vector group | sao | 378.463 | 399.973 | 0.94622× |
| Larger checked vector group | x-ray | 362.622 | 357.044 | 1.01562× |
| Larger checked vector group | xml | 1030.225 | 1271.346 | 0.81034× |
| Earlier hash-table prefetch | mr | 2288.228 | 2272.845 | 1.00677× |
| Earlier hash-table prefetch | sao | 369.874 | 386.591 | 0.95676× |
| Earlier hash-table prefetch | x-ray | 355.365 | 345.138 | 1.02963× |
| Earlier hash-table prefetch | xml | 993.530 | 1219.230 | 0.81488× |

The compiler refused the added vector backedge during checked control flow admission. The larger straight-line group passed that admission. Its matcher and cost-solver instructions remained identical to the release.
The earlier prefetch build retains both address bounds and moved both hints before the tree walk. It also emitted separate halfword stores where the published matcher used a paired word store.
All three tested candidates lost Level 12 x-ray and remain diagnostic builds.

[Raw measurements](timings.csv) · [Vector loop admission result](loop-refusal.txt)
