# Cost-loop cursors and bounded runtime bookkeeping on M1

The runtime combines the bounded owner's capacity claims with its registry in one allocation. It borrows the existing budget view when admitting another owner. The C11 consumer measured the same exact backing boundaries of 1,455,408 bytes at Level 6 and 9,122,804 bytes at Level 12 on the 200,003-byte test input. Work boundaries and denial results also matched. [Runtime patch](runtime-bookkeeping.patch.gz) · [Runtime-only C11 consumer](borrow-budget-consumer.txt)

All 47 compact-runtime tests passed in each of two optimized builds with 1 and 12 inline owner records. The test crate compiled the production runtime module and its existing tests directly against the locked core and hashing dependencies. [Default records](tests/compact-runtime-1.txt) · [Library records](tests/compact-runtime-12.txt) · [Mech change](https://github.com/mech-lang/mech/commit/173977fba4905357d7937a4b15a7f801ae96b985)

## Packaged archive

The standard two-level CLI emitted a standalone Apple Silicon archive with both unchanged Cranelift program objects and the updated runtime. The relocated C11 consumer passed. All 186 Mech streams matched the previous package and inflated independently. [Archive](mechdeflate.tar.gz) · [Checksum](archive.sha256) · [Manifest](manifest.json) · [Consumer](tests/package-consumer.txt) · [Concurrent calls and 8 MiB fallback](tests/concurrent-and-tight-budget.txt)

The M1 pass measured each implementation once per case, with alternating implementation order. Both levels cover the same 81 fixtures and 12 Silesia files as the prior published package. The warm paired screen below uses a different invocation schedule. Each result file keeps every measured case and both elapsed and thread CPU times. [Prior package measurements](../../README.md#packaged-m1-comparison) · [Level 6](package-level6.json.gz) · [Level 12](package-level12.json.gz)

| Level | Suite | Prior package wins | New package wins | Mech s | libdeflate s | Mech / libdeflate |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 6 | fixtures | 67/81 | 66/81 | 0.037065 | 0.054779 | 0.6766× |
| 6 | silesia | 12/12 | 12/12 | 1.441884 | 1.878861 | 0.7674× |
| 12 | fixtures | 68/81 | 65/81 | 0.351473 | 0.487265 | 0.7213× |
| 12 | silesia | 11/12 | 11/12 | 27.991305 | 33.575555 | 0.8337× |

X-ray was the sole Level 12 Silesia loss at 351.342 ms versus 344.658 ms, or 1.94% longer. The one-call fixture counts fell by one at Level 6 and three at Level 12 compared with the prior package. Level 6's Silesia outputs matched libdeflate byte for byte. The fixture outputs retained their prior sizes, including seven that use fewer bytes than libdeflate at Level 6.

Rebuild the runtime from `173977fba4905357d7937a4b15a7f801ae96b985` with the pinned CLI and the [existing package and timing scripts](../../replay). Both compiler settings files, the source and profile inputs, the runtime lockfile and the generated binding are in the archive. The [base release recipe](../../README.md#rebuild) identifies the comparator and the restored input data.

## Paired diagnostics

Both executable links enter the public C11 API, sharing the frozen Cranelift encoder objects, allocator and pinned libdeflate. Each fixture has one correctness warmup and two timed calls. X-ray has four timed calls. Link order and Mech/libdeflate order alternate. The runner verifies all streams by independent inflate and checks frozen output on each call. Counts use per-case median elapsed times. [Runner](../outlined-reads-and-short-calls/compare.py) · [Timing driver](../outlined-reads-and-short-calls/paired-driver.c)

| Level | Suite | Prior archive wins | Bookkeeping candidate wins | Prior Mech / libdeflate ms | Candidate Mech / libdeflate ms |
| --- | --- | ---: | ---: | ---: | ---: |
| 6 | 81 fixtures | 75 | 77 | 27.398 / 46.491 | 27.342 / 46.562 |
| 6 | 12 Silesia files | 12 | 12 | 1,441.763 / 1,878.881 | 1,439.036 / 1,877.254 |
| 12 | 81 fixtures | 75 | 77 | 350.496 / 486.381 | 350.457 / 486.752 |
| 12 | x-ray | 0 | 0 | 351.052 / 345.401 | 350.686 / 345.091 |

[Level 6 paired samples](bookkeeping-against-release-6.json.gz) · [Level 12 paired samples](bookkeeping-against-release-12.json.gz)

Combining the allocations alone reached 77 versus 75 fixture wins at Level 6 and 74 versus 75 at Level 12. Adding the borrowed budget view in a comparison against the combined allocations reached 74 versus 73 at Level 6 and 77 versus 72 at Level 12. Each comparison has its own measured baseline. [Allocation-only Level 6](inline-registry-6.json.gz) · [Allocation-only Level 12](inline-registry-12.json.gz) · [Budget-view Level 6](borrow-budget-6.json.gz) · [Budget-view Level 12](borrow-budget-12.json.gz)

## Match and solver trials

| Trial | Comparator | Level | Fixture wins, comparator → candidate | Candidate x-ray Mech / libdeflate ms |
| --- | --- | ---: | ---: | ---: |
| [Test the exact short period before checking diversity](medium-order-6.json.gz) | Prior archive | 6 | 76 → 75 | |
| [Check geometry before dispatching the two search phases](checked-vector-packets-6.json.gz) | Prior archive | 6 | 77 → 76 | |
| [Carry read cursors in the loop body](pointer-carry.json.gz) | Unweighted build | 12 | 72 → 77 | 356.028 / 345.208 |
| [Compare two adjacent keys with separate accumulators](scalar-pair.json.gz) | Unweighted build | 12 | 74 → 76 | 362.782 / 345.312 |
| [Carry cursors with restored register weights](weighted-pointer-carry.json.gz) | Prior archive | 12 | 73 → 73 | 356.042 / 345.863 |
| [Carry cursors with restored code layout](laid-pointer-carry.json.gz) | Prior archive | 12 | 75 → 74 | 352.087 / 345.186 |
| [Carry cursors inside packed key comparisons](packed-cursors.json.gz) | Unweighted build | 12 | 74 → 75 | 357.176 / 345.270 |
| [Carry packed cursors with restored register weights](weighted-packed-cursors.json.gz) | Prior archive | 12 | 75 → 75 | 356.880 / 345.393 |
| [Carry packed cursors with restored code layout](laid-packed-cursors.json.gz) | Prior archive | 12 | 75 → 70 | 352.228 / 345.109 |

Selecting an immutable input in the medium search phase emitted the same Level 6 object. The wider packed comparison setting also emitted the same Level 12 object as its unweighted control. The body-cursor improvement over the unweighted comparator did not carry through to the original archive layout. The deployed cost solver uses its existing configuration. [Object and sample hashes](identities.json) · [Diagnostic configurations](configs) · [Remapped profiles](profiles) · [Short-period patch](period-before-diversity.mec.patch.gz) · [Packed-cursor patch](packed-cursor-lowering.patch.gz)

For diagnostic builds, place each configuration beside a `profiles` directory containing the base release profiles and the supplemental profiles saved here. The cursor-in-packed-loop variants use the saved lowering patch. See the [base release recipe](../../README.md#rebuild) for pinned inputs and compiler flags.
