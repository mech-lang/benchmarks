# Level 6 suffix search loop on Apple M1

The original suffix search carries a tagged state across loop iterations.
The compact numeric proof rejected the carrier at both compiled search
sites. An ordinary tail-recursive function carrying scalar parameters
passed the proof at both sites. The loop reads the input and predecessor
table and returns one encoded match word.

| Loop result | Separate suffix functions | Mech seconds | Paired incumbent seconds | Elapsed change |
| --- | ---: | ---: | ---: | ---: |
| Scalar | 0 | 2.948925 | 2.832970 | +4.09% |
| Nested scalar record | 2 | 3.116599 | 2.834020 | +9.97% |
| Record with read-only views | 2 | 3.112927 | 2.833647 | +9.86% |

Each separate suffix function has a corresponding contiguous-view
implementation. The scalar result stayed in the enclosing native function.
The contiguous-view implementation still checks layout before the second
prefix read and compares the masked predecessor index against its current
view length on each visit. The separate functions add a call and stack
exchange to each search.

All three builds produced the incumbent streams on all 81 fixtures and
matched pinned libdeflate on all 12 Silesia files. Fixture verification
checked destination prefixes and independently inflated each stream.
The Silesia timing screen used one warmup and all six actor orders in
each traversal. Each total averages the forward and reverse sums of
per-file medians. The qualified incumbent measured 2.833282 s in its
separate complete run. [Qualified build](../../window-suffix-monotone/README.md)

[Per-file results](summary.json) · [Raw observations, sources, and proof inventories](observations.json.gz) ·
[Source generator](prepare-window-suffix-result.py) · [Proof inventory driver](inventory.rs) · [Driver build command](build-inventory.json)

## Grouped reads and scalar helper results

The grouped-read variants check the distance before entering the region
that reads the predecessor and suffix. The compiler variant admits an
unsigned scalar result for a read-only two-view loop when the existing
proof covers its frame and every exit. Both suffix sites gained direct
numeric helper symbols. A build of the original tagged source with that
compiler and setting reproduced the qualified object and executable
byte for byte.

| Variant | Mech seconds | Paired incumbent seconds | Elapsed change |
| --- | ---: | ---: | ---: |
| Grouped reads, scalar | 0.409408 | 0.396410 | +3.28% |
| Grouped reads, nested record | 0.422925 | 0.396459 | +6.68% |
| Separate scalar helpers | 0.433079 | 0.396288 | +9.28% |
| Separate scalar helpers with grouped reads | 0.424813 | 0.396268 | +7.20% |

These sums cover `dickens`, `x-ray`, and `xml`. All four candidates
matched the incumbent streams and destination prefixes on all 81
fixtures. All three screened Silesia streams matched libdeflate.
Enabling the existing selective inliner for the four grouped-read helper
symbols produced the identical object. The calls originate in the
unobserved compact entry, and the existing inliner applies at checked
entries and checked phases.

[Three-file results](followup-summary.json) ·
[Raw follow-up observations, checks, and settings](followup-observations.json.gz) ·
[Scalar helper compiler patch](readonly-scalar-results.patch)
