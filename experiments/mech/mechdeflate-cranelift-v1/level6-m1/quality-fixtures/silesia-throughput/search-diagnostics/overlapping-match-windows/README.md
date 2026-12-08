# Overlapping match comparisons in the Level 6 parser

A successful suffix comparison starting within the first four bytes
verifies a contiguous run when the four-byte prefix also matches.
The Extend variant begins extension after that verified run. The
Merged variant also checks the covered bytes with a single masked
eight-byte comparison when the input has a full word available.
Both variants use the qualified Cranelift compiler and settings.

All 81 fixture streams and destination prefixes matched the qualified
worker. The same 74 streams matched libdeflate and seven were smaller.
Each of the 12 Silesia streams matched libdeflate byte for byte and
passed independent inflation. The streams total 67,509,984 bytes.

The timing screen covered dickens, mozilla, nci, webster, and x-ray.
Each traversal used all six actor orders. The totals average the sums
of the per-file medians.

| Variant | Candidate | Qualified Mech | Pinned libdeflate | Candidate / libdeflate | Change vs qualified Mech |
| --- | ---: | ---: | ---: | ---: | ---: |
| Extend | 1.992120 s | 1.950071 s | 1.294155 s | 1.5393× | +2.16% |
| Merged | 2.109767 s | 1.973850 s | 1.310062 s | 1.6104× | +6.89% |

[Build pins and timings](summary.json) · [Timing blocks and stream checks](observations.json.gz)
· [Sources and canonical artifacts](sources.tar.gz) · [Builder](build.py)
