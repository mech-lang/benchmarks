# Reusing Level 6 observation counts

The Minimum build gets the literal count from the number of observations
and the number of match tokens. It uses that count to recalculate the
minimum match width. The Split build also sums even and odd classes
together, derives the last match bin from the number of tokens, and
computes the split delta from the two cumulative histograms. Both builds
use the same match selection and split threshold.

The count model checked 16,390 bounded frequency snapshots, including
empty and maximal counts. Both builds reproduced all 81 fixture streams
and destination prefixes, including the 74 streams that match libdeflate
and the seven smaller streams. Independent inflation verified all 12
Silesia streams and they matched libdeflate at 67,509,984 total bytes.

The paired timing screen covered dickens, mozilla, nci, webster, and x-ray,
with all six actor orders in each traversal. The totals average the two
sums of per-file medians.

| Variant | Candidate | Qualified Mech | libdeflate | Candidate / libdeflate | Change vs qualified Mech |
| --- | ---: | ---: | ---: | ---: | ---: |
| Minimum | 2.122064 s | 2.148470 s | 1.408628 s | 1.5065× | -1.23% |
| Split | 2.214533 s | 2.226690 s | 1.453822 s | 1.5232× | -0.55% |

[Timings and build hashes](summary.json) · [Timing blocks and verified streams](observations.json.gz)
· [Canonical programs and settings](sources.tar.gz) · [Builder](build.py) · [Count model](check-counts.py)

## Full Minimum comparison

This build won 81/81 fixtures in both directions. The closest fixture
was `prefix-natural-1048576` at 0.9913× libdeflate's time.
All 81 streams and destination prefixes matched the previous qualified
Mech build. All 12 Silesia streams matched libdeflate byte for byte.

Across Silesia the candidate took 2.810772 s, compared
with 2.820194 s for paired Mech and 1.874343 s
for libdeflate. It used 1.4996× libdeflate's time and saved
9.421 ms against Mech. The Silesia timing wins were
0/12 forward and 0/12 reverse.
The absolute goal is 1.068877 s.

The saved canonical bytecode and compiler settings reproduced the native
object and executable byte for byte. The Minimum build is the new local
reference.

[Full results](full-minimum-summary.json) · [Raw blocks and stream checks](full-minimum-observations.json.gz)
· [Replay hashes](minimum-replay.json) · [Compiler recipe](../../window-suffix-monotone/README.md)
