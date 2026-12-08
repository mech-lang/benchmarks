# Reusing the confirmed prefix and suffix in match extension

A successful search candidate has the first four bytes and a second
four-byte span ending at the current best length. The overlapping-prefix
build skips those bytes when they form a contiguous match. The one-word-gap
build also confirms an intervening gap of up to eight bytes in one
comparison. The model checked 940,284 admitted cases for both variants.

Both native builds reproduced all 81 Mech fixture streams and all
12 pinned libdeflate Silesia streams after independent inflation
and destination-prefix verification. Silesia totaled 67,509,984 bytes.

Each direction used all six actor orders on dickens, mozilla, nci,
webster, and x-ray. The paired Mech control used unweighted register
allocation with the parser in the entry function.

| Build | Mech | Paired Mech | libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| Overlapping prefix | 1.872332 s | 1.854357 s | 1.286292 s | +0.97% |
| One-word gap | 1.818491 s | 1.795090 s | 1.265706 s | +1.30% |

The overlapping-prefix result changed from 0.88% faster forward
to 2.72% slower in reverse. The paired libdeflate totals increased
in reverse in both comparisons. Every recorded block is retained.

[Timings and build pins](summary.json) · [Raw observations](observations.json.gz)
· [Build inputs](sources.tar.gz) · [Match extension model](check-extension.py)
