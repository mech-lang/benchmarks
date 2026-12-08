# Level 6 delayed short-copy diagnostics on Apple M1

These C prototypes try to turn short runs of literals into copies
without displacing any regular match chosen by the parser. The history
lookup reuses the two preceding positions in the three-byte bucket.
The best size, recent, also tests the previous distance after a
short gap and emits profitable prefixes of pending copies.

The paired shallow worker produced 67,959,054 Silesia bytes.
Recent replaced 187,863 literals with 60,497 copies and saved
18,038 bytes. The recent output was 431,032 bytes over the
libdeflate total. X-ray was the single file at or below libdeflate.
The shared variants use extra tags under the four-byte hash
to replace independent five-byte lookups.

Every worker passed independent inflation and destination-prefix
checks on all 81 fixtures and all 12 Silesia files. The qualified
Mech worker remains the 2.833 s build.
[Qualified Mech evidence](../../window-suffix-monotone/README.md)

| C candidate | Silesia bytes | Bytes over libdeflate | Files at or below libdeflate |
| --- | ---: | ---: | ---: |
| three | 67,944,129 | +434,145 | 1/12 |
| short | 67,941,125 | +431,141 | 1/12 |
| partial | 67,941,066 | +431,082 | 1/12 |
| recent | 67,941,016 | +431,032 | 1/12 |
| shared-four | 68,021,658 | +511,674 | 1/12 |
| shared-two | 68,455,237 | +945,253 | 1/12 |
| shared-only | 68,445,557 | +935,573 | 1/12 |

Each timing screen used six actor orders in each traversal. The
totals average the two sums of per-file medians. Recent was paired
with the shallow worker on all 12 files. Shared-four was paired
with recent on dickens, mozilla, nci, webster, and x-ray.

| C candidate | Files | Candidate | Paired worker | libdeflate | Candidate / libdeflate | Change vs paired worker |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| recent | 12 | 2.298501 s | 2.108910 s | 1.875243 s | 1.2257× | +8.99% |
| shared-four | 5 | 1.640360 s | 1.550036 s | 1.250021 s | 1.3123× | +5.83% |

[Per-file streams and raw timing blocks](observations.json.gz) ·
[Summary and source hashes](summary.json) ·
[C sources and build inputs](source.tar.gz) ·
[Verification driver](verify-c.py)
