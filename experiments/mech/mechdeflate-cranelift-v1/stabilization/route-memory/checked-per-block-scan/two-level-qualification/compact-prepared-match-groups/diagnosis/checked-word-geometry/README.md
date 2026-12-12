# Reusing exact phase geometry for packed Level 6 reads

The short match-search profile attributed 131 samples on `prefix-natural-1024` to phase 41977. Two of the most sampled offsets were in the path containing an eight-byte load guard. Its generated code checked both row and column for unit geometry before separately testing the current readable length. The compiler's root report already proved the vector entry guards in phases 41977 and 56908.

The diagnostic reuses the current immutable array's admitted shape for the packed word read in those phases. A word pack without a proved source window retains its current length check and checked scalar fallback. The compiler verified the resulting production memory effects. The number of conditional-set instructions in the emitted vector bodies fell from 14 to 7 in phase 41977 and from 22 to 13 in phase 56908. [Compiler patch](read-pack-geometry.patch.gz) · [Build configuration](level6.mcfg) · [Object identities](identities.json)

Both links use the [bookkeeping package](../cost-cursors-and-bookkeeping/README.md) and its pinned libdeflate. The candidate link supplies the newly verified Level 6 object. A link map confirmed that the C11 call used that object. The existing balanced C11 runner checked the frozen outputs and inflated every sample. [Complete observations](observations.json.gz)

| Suite | Archive wins | Candidate wins | Archive Mech / libdeflate ms | Candidate Mech / libdeflate ms |
| --- | ---: | ---: | ---: | ---: |
| Fixtures | 76/81 | 76/81 | 29.020 / 48.711 | 28.953 / 48.763 |
| Silesia | 12/12 | 12/12 | 1,444.991 / 1,878.049 | 1,441.553 / 1,877.550 |

`prefix-natural-1024` improved from 25.416 µs to 23.458 µs in the matched screen. It remained slower than libdeflate's 16.605 µs on the candidate link. `prefix-natural-4096` improved from 39.042 µs to 38.458 µs and remained slower than libdeflate's 37.480 µs. The periodic prefix gained a win and the 8 KiB natural prefix lost one in this screen. The checked geometry change is available as a diagnostic for the subsequent length proof work.

To reproduce, apply the patch to the recorded compiler source and compile the packaged Level 6 source as `mechdeflate_l6.mec` with the saved configuration and stock Level 6 limits. Link the checked object ahead of the bookkeeping package in the [existing paired driver](../outlined-reads-and-short-calls/paired-driver.c) and run [compare.py](../outlined-reads-and-short-calls/compare.py) for Level 6 with both suites selected.
