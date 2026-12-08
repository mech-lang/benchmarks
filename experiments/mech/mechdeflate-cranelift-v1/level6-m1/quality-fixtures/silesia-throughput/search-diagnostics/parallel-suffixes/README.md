# Level 6 parallel suffix comparisons in the C match finder

The variants test four suffixes together when all four saved predecessor
positions are live and the suffix starts at least three bytes into the
match. They skip candidates before the first suffix hit. Subsequent
candidates use the ordinary check, since extending a hit can change
the required suffix.

| Mask calculation | Candidate | Paired four-position worker | Pinned libdeflate |
| --- | ---: | ---: | ---: |
| Scalar | 1.671 s | 1.642 s | 1.876 s |
| Vector | 1.671 s | 1.641 s | 1.875 s |

Both variants reproduced all 81 reference fixture streams and all 12
Silesia streams byte for byte. Independent inflation and destination
checks passed. Each timing comparison used all six actor orders in
each traversal. Corpus time averages the sums of the per-file medians.

[Per-file timings and hashes](summary.json) ·
[Observations, verification and source patches](observations.json.gz)
