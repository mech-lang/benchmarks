# Level 6 saved match distances and prefix runs

The C diagnostics evaluated two ways to reduce the predecessor search on
the M1. The direct parser can try a distance saved from the last committed
match or the last match in the same four-byte hash bucket. Every hit
still checks the input bytes, including at positions where the direct
parser would emit a literal. The early-exit variants accept a saved
candidate reaching 24 bytes or the existing nice length, whichever is less.

| Variant | Compressed bytes on Silesia |
| --- | ---: |
| Pinned libdeflate | 67,509,984 |
| Four visits, stride four | 68,446,525 |
| Four visits with recent distance | 68,356,465 |
| Four visits with per-prefix distance | 68,433,573 |
| Four visits with early exit | 68,453,440 |
| One visit, stride eight | 69,728,841 |
| One visit with recent and per-prefix distances | 69,553,103 |
| One visit with early exit | 69,650,087 |

The last committed distance recovered 90,060 bytes from the four-visit
control, including 54,524 on nci. Every diagnostic stream remained
larger than pinned libdeflate. The exact prefix-run variants maintained
the original search order and depth. Each bucket records the most recent
candidate with a different four- or five-byte prefix. Newer candidates
can skip the corresponding prefix check. Both variants reproduced all
12 Silesia streams and all 81 fixture streams from pinned libdeflate.

| Variant | Mean corpus time |
| --- | ---: |
| Four-visit direct-prefix control | 1.719 s |
| Most recent match distance | 1.821 s |
| Early exit using recent and per-prefix distances | 2.077 s |
| Exact four-byte prefix boundary | 2.171 s |
| Exact five-byte prefix boundary | 2.583 s |
| Pinned libdeflate in the exact comparison | 1.873 s |

Each timed comparison used the original fixture host with all six actor
orders in both traversals. Corpus time averages the sums of the
per-file medians. Every measured stream independently inflated to its
input and preserved its destination prefix.

[Sizes, timings, and worker hashes](summary.json) ·
[Observations, build scripts, and source patches](observations.json.gz)
