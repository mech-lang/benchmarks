# Register weights propagated through control flow

A block with one successor always reaches that successor when
it finishes. A block with one predecessor can only be reached
from that predecessor. These variants propagate the maximum
sample-based visit estimate through these edges. The blended
profile also uses the original sampled-time estimates.

The linked workers used the same Mech source, canonical program
and Cranelift compiler. Each preserved all 81 fixture streams
and destination prefixes and matched libdeflate byte for byte
on all 12 Silesia files. Independent inflation recovered every input.

| Five-file build | Candidate | Paired Mech | libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| flow-visits | 1.747926 s | 1.761191 s | 1.249078 s | -0.75% |
| flow-blend | 1.747123 s | 1.761608 s | 1.249489 s | -0.82% |

Each traversal used all six actor orders. The totals average the
sums of per-file medians. The selected profile was `flow-blend`.

[Timing summary](summary.json) · [Observations](observations.json.gz) · [Build inputs](sources.tar.gz) · [Weight profiles](profiles.tar.gz)

## Full propagated register weights comparison

This build won 81/81 fixtures in both directions. The closest fixture
was `prefix-natural-1048576` at 0.9981× libdeflate's time.
All 81 streams and destination prefixes matched the previous qualified
Mech build. All 12 Silesia streams matched libdeflate byte for byte.

Across Silesia the candidate took 2.616227 s, compared
with 2.637186 s for paired Mech and 1.874851 s
for libdeflate. It used 1.3954× libdeflate's time and saved
20.959 ms against Mech. The Silesia timing wins were
0/12 forward and 0/12 reverse.
The absolute goal is 1.068877 s.

The saved canonical bytecode and compiler settings reproduced the native
object and executable byte for byte. The propagated register weights build is the new local
reference.

[Full results](full-flow-blend-summary.json) · [Raw blocks and stream checks](full-flow-blend-observations.json.gz)
· [Replay hashes](flow-blend-replay.json) · [Compiler recipe](../../window-suffix-monotone/README.md)

The replay unpacked the saved program, settings, and selected profile.
It verified their hashes and rebound the settings to the unpacked
profile before emission. These weights apply to this exact lowering.

[Package replay command](replay-package.sh) · [Selected profile](selected.txt)
