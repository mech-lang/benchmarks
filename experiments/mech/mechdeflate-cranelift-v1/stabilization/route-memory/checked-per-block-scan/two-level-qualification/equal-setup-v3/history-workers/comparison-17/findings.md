# A 128-byte gain leaves 14 reused fixture losses on M1

| Level | Default reuse | Default fresh | Tuned reuse | Tuned fresh | Default Silesia reuse / fresh | Tuned Silesia reuse / fresh |
|---|---:|---:|---:|---:|---:|---:|
| 6 | 49/81 | 58/81 | 72/81 | 81/81 | 0/12 and 0/12 | 12/12 and 12/12 |
| 12 | 3/81 | 7/81 | 76/81 | 81/81 | 0/12 and 0/12 | 12/12 and 12/12 |

The tuned M1 score rose from 357 to **358 of 372**. Default stayed at 117 of 372. Neither meets the joint target. The [scorecard](changes.md) lists all misses, CPU, thread counts and alternating controls. The [Silesia changes](silesia-deltas.md) give every time change for both peers under both configurations. [Absolute Silesia times](README.md) include elapsed time and worker CPU. [Tuned](tuned-changes.csv) and [default](default-changes.csv) include every fixture, full-file and alternating-length pair against the preceding build. [All four runs](all.csv) show the original reference, previous tuned, current tuned and current default.

## What changed

[The proof](../proof-17/README.md) uses the actual count from an unfiltered scalar range to size a row when every completed iteration emits one element. No compressor constant or program name selects the optimization. [An allocation trace](../../call-profiles/range-allocations/README.md) confirmed seven fewer requests on 128-biased-dynamic, from 27 to 20. Level 6 reuse improved from 5,493.93 ns to 5,069.96 ns, a 7.7% reduction. The C peer took 5,509.68 ns, up 202.43 ns. Mech also beat the previous C median of 5,307.25 ns. This was the only verdict change. The [separate development run](../../call-profiles/fixture-check/results17/README.md) also gained this case.

Every remaining loss uses a reused context. Nine short stored calls took 22.26 to 24.90 ns, above C at 13.51 to 18.35 ns. Natural and Reymont 1,024-byte prefixes lost at both levels. Their Mech medians trailed C by 2.61 and 2.63 µs at Level 6 and 1.05 and 1.25 µs at Level 12. Both names cover the same input bytes. Natural 4,096 still trailed at Level 6 by 443 ns. Neither the 1,024-byte text pair nor the 4,096-byte case had fewer allocations.

## Slowdowns and uncertainty

The tuned build was slower than the preceding tuned build on 105 of 324 fixture comparisons and 45 of 48 Silesia comparisons. Its C peer was slower on 157 fixtures and 44 full files. Only mozilla at Level 6 and reused dickens at Level 12 improved on Silesia. The biggest increase was Level 12 fresh nci. Mech rose 432.000 ms to 8,085.577 ms while C rose 513.251 ms to 9,619.646 ms. Level 12 used the same program object in both tuned runs. The closest current Silesia result was Level 12 fresh x-ray at 362.127 ms for Mech and 365.066 ms for C.

At Level 6 the median change across files in the ratio of Mech to C elapsed time was +1.72% with reuse and +2.20% fresh. Nine of 12 ratios rose under each setup policy. At Level 12 the corresponding medians were −0.06% and −0.10%. The runs do not isolate compilation effects from changes in machine speed or scheduling. The default build slowed on 311 fixture and 28 Silesia comparisons. Its paired C measurements rose on 302 fixtures and 24 full-file comparisons.

The separate fixture development run recorded 139 slower Mech comparisons. Its natural 262,144-byte slowdown did not repeat here. In the full run that case improved by 0.23 µs with reuse and 17.25 µs fresh. Alternating lengths under reuse cost 1.019× and 0.986× the mean of the fixed lengths in tuned builds. Default Level 6 still cost 2.538×. The alternating median moved from 381.27 to 382.81 ns while the empty-input median fell from 325.60 to 149.94 ns.

## Reproduction

Both raw transcripts replayed to byte-identical ledgers and reports. The [plan](../proof-17/PLAN.md) gives the comparison commands. Run `python3 -B deltas.py NEW` here with an empty destination directory for the two additional CSV reports and the Silesia delta tables. M3 testing and independent unseen inputs remain outstanding.
