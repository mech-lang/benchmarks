# Level 12 output writer diagnostic

The sample of the exact published C11 archive found the output loop repeatedly narrowing and appending bytes inside `mech_compact_closed_checked`. The matcher and cost-selection phase account for the largest sample counts. A compiler replay produced a byte-identical object and bound all eight byte stores in the sampled loop to source action 7940. The sample and its source mapping are recorded separately from elapsed timings. [Profile summary](profile-summary.json) · [Source ranges](hot-source-ranges.json)

The existing byte-at-a-time path was compared with a checked writer that uses one halfword for two bytes and one 32-bit store for four bytes. Counts of three and five through seven append the remaining bytes at fixed offsets. The first variant used overlapping end stores with a variable address. Selected-effect checking rejected that variant. The fixed-offset variant compiled and produced all 81 frozen Level 12 fixture streams, plus the exact streams for `x-ray`, `sao`, and `mr`. All sampled outputs inflated independently.

| Silesia file | Archive Mech ms | Candidate Mech ms | Candidate run libdeflate ms |
| --- | ---: | ---: | ---: |
| x-ray | 355.153 | 351.858 | 350.935 |
| sao | 363.869 | 363.251 | 384.894 |
| mr | 2238.739 | 2243.184 | 2270.815 |

These are medians after an excluded correctness warmup. There are four timed observations per build for `x-ray` and two for each other file. The candidate won two of four against libdeflate on `x-ray`. The two faster libdeflate calls took 345.199 and 345.427 ms and the candidate lost both. The archive and candidate were within 1.1 ms of each other in those rounds. The candidate's one-call fixture pass measured 67/81 wins.

The compiler change remains a diagnostic. [Silesia observations](observations.json) · [Fixture observations](fixtures.json) · [Object and actor identities](inputs.json)

A follow-up enabled the new store order only at source action 7940. The generated object passed selected-effect checking. In four timed `x-ray` pairs, the archive's median Mech time was 351.003 ms and the scoped candidate's was 352.476 ms. The scoped candidate won a single pair when libdeflate took 353.703 ms. Exact compressed streams were retained throughout. [Scoped observations](scoped-xray-observations.json)
