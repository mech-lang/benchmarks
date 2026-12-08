# Separately compiled regions of the Level 6 parser

The four trials use identical canonical bytecode. The compiler
found and verified checked regions around loops identified in
the saved control-flow graph and register profile. Each region
has a single normal continuation. The largest region includes
most of the large-input parser. The smallest spans a match seek.

All four builds reproduced all 81 fixture streams and destination
prefixes, and matched libdeflate byte for byte on all 12 Silesia
files. Each verified stream passed independent inflation.

| Five-file build | Region code bytes | Candidate | Paired Mech | libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: | ---: |
| match-scan | 31,856 | 1.800741 s | 1.816100 s | 1.278676 s | -0.85% |
| block | 74,168 | 1.766651 s | 1.769100 s | 1.249882 s | -0.14% |
| parser | 114,720 | 1.736636 s | 1.769822 s | 1.251596 s | -1.88% |
| seek | 5,580 | 1.909163 s | 1.845439 s | 1.300004 s | +3.45% |

Each direction used all six actor orders. Both Mech actors in the
screen used unweighted register allocation. The full comparison
pairs the selected parser build with the qualified weighted worker.

[Timing summary](summary.json) · [Observations](observations.json.gz) · [Build inputs](sources.tar.gz) · [Region discovery](region-candidates.json)

## Full separately compiled parser comparison

This build won 81/81 fixtures in both directions. The closest fixture
was `prefix-natural-131072` at 0.9836× libdeflate's time.
All 81 streams and destination prefixes matched the previous qualified
Mech build. All 12 Silesia streams matched libdeflate byte for byte.

Across Silesia the candidate took 2.598124 s, compared
with 2.606236 s for paired Mech and 1.874717 s
for libdeflate. It used 1.3859× libdeflate's time and saved
8.112 ms against Mech. The Silesia timing wins were
0/12 forward and 0/12 reverse.
The absolute goal is 1.068877 s.

The saved canonical bytecode and compiler settings reproduced the native
object and executable byte for byte. The separately compiled parser build is the new local
reference.

[Full results](full-parser-summary.json) · [Raw blocks and stream checks](full-parser-observations.json.gz)
· [Replay command](replay-package.sh) · [Replay hashes](parser-replay.json)
· [Compiler recipe](../../window-suffix-monotone/README.md)
