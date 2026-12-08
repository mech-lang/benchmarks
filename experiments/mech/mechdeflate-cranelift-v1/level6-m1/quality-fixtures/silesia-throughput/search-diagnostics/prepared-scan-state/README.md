# Keeping the prepared scan index invariant

A lazy match can prepare more history only after it reaches the
prepared scan limit. At that point the scan cannot recur. The
invariant version carries the initial index on the recursive edge.
The choice version also resolves lookahead with the immutable links
and literal frequencies before accepting a match or handing off to
the ordinary lookahead at the scan boundary.

All 81 fixture streams and prefixes reproduced the qualified worker.
All 12 Silesia streams matched libdeflate. Independent inflation
recovered every input.

| Five-file build | Candidate | Paired Mech | libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| Invariant | 1.834436 s | 1.798691 s | 1.250298 s | +1.99% |
| Choice | 1.827573 s | 1.798940 s | 1.248600 s | +1.59% |

These totals average the sums of per-file medians across both
traversals, each with all six actor orders.

[Summary](summary.json) · [Raw observations](observations.json.gz) · [Build inputs](sources.tar.gz)
