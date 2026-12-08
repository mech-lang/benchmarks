# Register profiling after simplifying the successful match path

The Mech source tests the packed result before extending a match,
decoding its distance, and choosing the next visit. The source
change preserved candidate order, remaining visits, and the
minimum lengths. It saved 1.01% on the unweighted paired screen.

A fresh capture reproduced the changed source's unweighted
executable byte for byte. The CPU samples came from that image.
The builder used the qualified per-file times to scale each file's
share, then emitted one profile based on sampled time and another
blending those weights with estimated visits propagated through
single-predecessor and single-successor edges.

Both workers preserved all 81 fixture streams and destination
prefixes, and matched libdeflate byte for byte across Silesia.
Independent inflation recovered every input.

| Five-file build | Candidate | Paired Mech | libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| sample-time | 1.751933 s | 1.747082 s | 1.249080 s | +0.28% |
| flow-blend | 1.740088 s | 1.747077 s | 1.249980 s | -0.40% |

Each traversal used all six actor orders. The totals average the
two sums of per-file medians. The `flow-blend` build ran faster in
both orders and advanced to the full comparison.

[Timing summary](summary.json) · [Observations](observations.json.gz) · [Build inputs](sources.tar.gz) · [Samples and weights](profiles.tar.gz) · [Source trial](../window-result-guards/README.md)

## Full match search with sampled register weights comparison

This build won 81/81 fixtures in both directions. The closest fixture
was `prefix-natural-1048576` at 0.9867× libdeflate's time.
All 81 streams and destination prefixes matched the previous qualified
Mech build. All 12 Silesia streams matched libdeflate byte for byte.

Across Silesia the candidate took 2.605575 s, compared
with 2.615100 s for paired Mech and 1.874607 s
for libdeflate. It used 1.3899× libdeflate's time and saved
9.525 ms against Mech. The Silesia timing wins were
0/12 forward and 0/12 reverse.
The absolute goal is 1.068877 s.

The saved canonical bytecode and compiler settings reproduced the native
object and executable byte for byte. The match search with sampled register weights build is the new local
reference.

[Full results](full-flow-blend-summary.json) · [Raw blocks and stream checks](full-flow-blend-observations.json.gz)
· [Replay hashes](flow-blend-replay.json) · [Compiler recipe](../../window-suffix-monotone/README.md)

The replay used the settings, canonical program and profile unpacked
from the evidence archives. It verified their hashes and pointed the
settings at the unpacked profile before emission.

[Package replay command](replay-package.sh) · [Selected profile](selected.txt)
