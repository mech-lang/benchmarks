# Level 6 scalar suffix-loop results on Apple M1

The sampled state comparisons were in the two instances of the
suffix search. The alternatives carry a scalar result from each
candidate visit. A hit returns a reserved value. A miss returns the
next distance while consuming the same search budget. The bounded
variant computes the distance limit on entry and checks the next
distance against it before recursing. Candidate read order and
match choice are preserved.

| Loop result | Mech seconds | Paired incumbent seconds | Elapsed change |
| --- | ---: | ---: | ---: |
| Zero signals a match | 1.138676 | 1.061197 | +7.30% |
| High bit signals a match | 1.134458 | 1.060704 | +6.95% |
| Zero signals a match, limit selected on entry | 1.119841 | 1.059892 | +5.66% |

The screen covers `mr`, `sao`, `x-ray`, and `webster`. It uses
all six actor orders in both traversals. Each reported time
averages the forward and reverse sums of per-file medians.
Every candidate reproduced the four pinned libdeflate streams
and all 81 qualified fixture streams. Independent inflation and
destination-prefix verification passed.

[Paired timings](summary.json) ·
[Raw measurements, verification, and source snapshots](observations.json.gz) ·
[Source generator](prepare-suffix-outcome.py) ·
[Mapped suffix samples](../entry-byte-views/README.md) ·
[Complete qualified run](../../window-suffix-monotone/README.md)
