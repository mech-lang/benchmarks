# Single-pass public archive diagnostics on Apple M1

The [archive](../mechdeflate.tar.gz) missed the elapsed-time target on both levels. Neither level has passed performance qualification for this archive.

Each pairing used one timed call per encoder and input, without a warmup. The first encoder alternates between cases. Total time is the sum of all calls on the suite. Lower Mech/libdeflate ratios are faster. Cold startup can dominate tiny inputs. The fixture pass overlapped a separate compiler build.

| Level | Suite | Faster | Mech (s) | libdeflate (s) | Time ratio | Mech bytes | libdeflate bytes | Identical |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | Fixtures | 63/81 | 0.039040 | 0.046565 | 0.8384× | 2,555,263 | 2,555,922 | 74/81 |
| 6 | Silesia | 0/12 | 5.780779 | 1.917558 | 3.0147× | 67,509,984 | 67,509,984 | 12/12 |
| 12 | Fixtures | 28/81 | 0.591703 | 0.501134 | 1.1807× | 2,505,599 | 2,505,599 | 81/81 |
| 12 | Silesia | 4/12 | 36.422858 | 34.430607 | 1.0579× | 64,681,628 | 64,681,628 | 12/12 |

All 186 Mech streams matched their frozen outputs and independently inflated. The seven Level 6 fixture differences from libdeflate all favor Mech in size. Sizes exclude any caller prefix. Level 12 Silesia timings include length. A separate verification retrieved streams from the same executables for digest comparison and inflation.

[Level 6 rows](quick6.json) · [Level 12 fixture rows](quick12.json) · [Level 12 Silesia rows](silesia-once.json) · [Silesia validation](checked-silesia.json) · [Hashes](bindings.json)

## Level 12 Silesia

| File | Mech (ms) | libdeflate (ms) | Time ratio | Bytes each |
| --- | ---: | ---: | ---: | ---: |
| xml | 1196.31 | 1225.56 | 0.9761× | 629,349 |
| x-ray | 664.52 | 344.91 | 1.9267× | 5,747,146 |
| mr | 2584.53 | 2266.66 | 1.1402× | 3,447,985 |
| dickens | 1387.89 | 1330.11 | 1.0434× | 3,679,105 |
| mozilla | 7035.42 | 6121.74 | 1.1493× | 18,241,312 |
| nci | 9486.52 | 9778.27 | 0.9702× | 2,748,273 |
| ooffice | 683.44 | 516.63 | 1.3229× | 2,994,086 |
| osdb | 1363.08 | 834.27 | 1.6339× | 3,608,138 |
| reymont | 1069.78 | 1151.43 | 0.9291× | 1,696,488 |
| samba | 3596.01 | 3530.33 | 1.0186× | 5,118,130 |
| sao | 623.25 | 387.79 | 1.6072× | 5,250,745 |
| webster | 6732.11 | 6942.92 | 0.9696× | 11,520,871 |

## Separate interrupted Level 6 campaign

The [schedule](interrupted-level6/plan.json) called for 21 sessions. Sessions 1–15 completed with all 2,790 case and order observations. The empty session 16 file is retained. The run stopped before completion. No sessions were substituted. The full Level 12 campaign did not start.

The [interim summary](interrupted-level6/observed.json) uses median paired time ratios per traversal order across the 15 sessions. Totals sum case times after averaging the two order medians. No simultaneous-confidence qualification is claimed.

- Fixtures had 73/81 faster in both directions. Mech took 0.038116 s and libdeflate took 0.045811 s (0.8320×).
- Silesia had 0/12 faster in both directions. Mech took 5.634268 s and libdeflate took 1.877551 s (3.0009×).

## Reproduction

The [commands](reproduce.sh) use the original prepared input directories, [public drivers](../../../public-drivers) and pinned libdeflate objects. Original paths remain in the input records. Context creation, input loading, inflation, hashing and final result disposal are outside the timed calls.
