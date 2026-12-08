# Separate initial and lookahead suffix reads

The two variants apply the full-window check to the initial probe
or to lookahead. All 81 fixture streams and destination prefixes
matched the qualified worker. The 12 Silesia files matched
libdeflate byte for byte. Independent inflation recovered every input.

| Five-file build | Candidate | Paired Mech | libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| Eager | 1.789885 s | 1.799710 s | 1.249486 s | -0.55% |
| Lazy | 1.792968 s | 1.798811 s | 1.249592 s | -0.32% |

The totals average the per-file medians summed over each traversal.
Each traversal used all six actor orders. The initial probe version
had the larger decrease and ran faster in both orders.

[Summary](summary.json) · [Raw observations](observations.json.gz) · [Build inputs](sources.tar.gz)

## Full initial probe suffix read comparison

This build won 81/81 fixtures in both directions. The closest fixture
was `prefix-natural-8192` at 0.9913× libdeflate's time.
All 81 streams and destination prefixes matched the previous qualified
Mech build. All 12 Silesia streams matched libdeflate byte for byte.

Across Silesia the candidate took 2.677993 s, compared
with 2.691889 s for paired Mech and 1.875298 s
for libdeflate. It used 1.4280× libdeflate's time and saved
13.896 ms against Mech. The Silesia timing wins were
0/12 forward and 0/12 reverse.
The absolute goal is 1.068877 s.

The saved canonical bytecode and compiler settings reproduced the native
object and executable byte for byte. The initial probe suffix read build is the new local
reference.

[Full results](full-eager-summary.json) · [Raw blocks and stream checks](full-eager-observations.json.gz)
· [Replay hashes](eager-replay.json) · [Compiler recipe](../../window-suffix-monotone/README.md)
