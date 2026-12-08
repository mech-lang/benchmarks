# Match limits inside a scan block

The Level 6 large-input parser selects the full or tail match search once
per scan range. If the input has at least 258 bytes and the exclusive
range limit is at most input length minus 257, every probe in the range
has a full match window. Otherwise the parser computes the limit from
the remaining input at each probe. Lookahead, candidate ordering and the
block splitter retain their existing rules.

The boundary model covered 179,700 range admissions, 255 offsets for the
first mismatch, and 257 overlaps. All builds reproduced the previous Mech
streams and destination prefixes across 81 fixtures. They reproduced
libdeflate's raw DEFLATE output on all 12 Silesia files, with independent
inflation.

The five-file screen used the same worker and paired order as the
previous Mech build. Negative changes indicate lower time.

| Build | Time versus paired Mech |
| --- | ---: |
| Dispatch at each seek | +0.92% |
| Dispatch at each seek with overlapping word reads | +1.20% |
| Dispatch once per scan range | −0.79% |

[Screen summary](summary.json) · [Raw paired observations](observations.json.gz) · [Source and compiler settings](sources.tar.gz)

## Full block-dispatch comparison

This build won 81/81 fixtures in both directions. The closest fixture
was `prefix-natural-131072` at 0.9890× libdeflate's time.
All 81 streams and destination prefixes matched the previous qualified
Mech build. All 12 Silesia streams matched libdeflate byte for byte.

Across Silesia the candidate took 2.788201 s, compared
with 2.808971 s for paired Mech and 1.874846 s
for libdeflate. It used 1.4872× libdeflate's time and saved
20.770 ms against Mech. The Silesia timing wins were
0/12 forward and 0/12 reverse.
The absolute goal is 1.068877 s.

The saved canonical bytecode and compiler settings reproduced the native
object and executable byte for byte. The block-dispatch build is the new local
reference.

[Full results](full-block-summary.json) · [Raw blocks and stream checks](full-block-observations.json.gz)
· [Replay hashes](block-replay.json) · [Compiler recipe](../../window-suffix-monotone/README.md)
