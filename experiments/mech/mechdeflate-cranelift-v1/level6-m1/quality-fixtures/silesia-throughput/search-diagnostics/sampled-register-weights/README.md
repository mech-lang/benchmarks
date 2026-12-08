# Register allocation from Level 6 CPU samples

The capture build reproduced the qualified executable byte for byte.
The system profiler sampled two seconds of compression for each
Silesia file. All 16,393 samples inside the compact encoder entry
mapped to a lowered block in the exact capture. The profile stores
weights together with the expected lowered code so the compiler
can validate the profile before using it.

One variant weights blocks by sampled time. The second divides the
time by each block's emitted instruction count to estimate its
relative execution frequency. Both use the same source, bytecode,
compiler and library code. The compiler rebuilt them with separate
register weights.

Each build preserved all 81 fixture streams and destination
prefixes, and matched libdeflate on all 12 Silesia files.
Independent inflation recovered every input.

| Five-file build | Candidate | Paired Mech | libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| sample-time | 1.760890 s | 1.788224 s | 1.248788 s | -1.53% |
| sample-visits | 1.763709 s | 1.790280 s | 1.248803 s | -1.48% |

Each traversal used all six actor orders. The totals average the
two sums of per-file medians. The `sample-time` profile gave the
largest pooled improvement and saved time in both orders.

[Summary](summary.json) · [Raw observations](observations.json.gz) · [Build inputs](sources.tar.gz) · [Snapshots and weight profiles](profiles.tar.gz)

## Full sampled register allocation comparison

This build won 81/81 fixtures in both directions. The closest fixture
was `prefix-natural-1048576` at 0.9920× libdeflate's time.
All 81 streams and destination prefixes matched the previous qualified
Mech build. All 12 Silesia streams matched libdeflate byte for byte.

Across Silesia the candidate took 2.636433 s, compared
with 2.677976 s for paired Mech and 1.873767 s
for libdeflate. It used 1.4070× libdeflate's time and saved
41.544 ms against Mech. The Silesia timing wins were
0/12 forward and 0/12 reverse.
The absolute goal is 1.068877 s.

The saved canonical bytecode and compiler settings reproduced the native
object and executable byte for byte. The sampled register allocation build is the new local
reference.

[Full results](full-sample-time-summary.json) · [Raw blocks and stream checks](full-sample-time-observations.json.gz)
· [Replay hashes](sample-time-replay.json) · [Compiler recipe](../../window-suffix-monotone/README.md)

The package replay unpacked the canonical program and compiler settings
from the build archive and the selected weights from the profile archive.
It verified their hashes and changed the profile path to the unpacked
copy before rebuilding. For source edits, use the unweighted input
settings. The saved weights apply to the captured lowering.

[Package replay command](replay-package.sh) · [Selected profile](selected.txt)
