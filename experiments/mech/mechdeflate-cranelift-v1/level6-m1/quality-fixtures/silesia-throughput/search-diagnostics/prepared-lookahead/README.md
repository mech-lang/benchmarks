# Lookahead in the prepared Level 6 range

A scan ending at least 258 bytes before the input end and before
the prepared link boundary admits a full lookahead for every
position in that scan. That path keeps the existing link table and
fixed match-length limits. If a deferred match reaches the scan
boundary, the original lookahead continues the search.

The counted version updates each deferred literal's frequency at its
original decision. The batched version applies the same increments
after selecting the final match in the prepared range. The model
checked all 256 match lengths on 265 admitted lookahead windows.

Both builds independently inflated every output. They preserved all 81
qualified fixture streams and destination prefixes. All 12 Silesia
streams matched pinned libdeflate byte for byte.

| Five-file build | Candidate | Paired Mech | libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| Counted | 1.798857 s | 1.862773 s | 1.249443 s | −3.43% |
| Batched | 1.860835 s | 1.863103 s | 1.248997 s | −0.12% |

The totals average the sums of per-file medians across both traversals,
each with all six actor orders. The counted version ran faster in both
orders.

[Summary](summary.json) · [Raw timing and stream checks](observations.json.gz) · [Build inputs](sources.tar.gz) · [Admission model](check-admission.py)

## Full prepared lookahead comparison

This build won 81/81 fixtures in both directions. The closest fixture
was `heldout-slides-65537` at 0.9886× libdeflate's time.
All 81 streams and destination prefixes matched the previous qualified
Mech build. All 12 Silesia streams matched libdeflate byte for byte.

Across Silesia the candidate took 2.691263 s, compared
with 2.787139 s for paired Mech and 1.874825 s
for libdeflate. It used 1.4355× libdeflate's time and saved
95.876 ms against Mech. The Silesia timing wins were
0/12 forward and 0/12 reverse.
The absolute goal is 1.068877 s.

The saved canonical bytecode and compiler settings reproduced the native
object and executable byte for byte. The prepared lookahead build is the new local
reference.

[Full results](full-counted-summary.json) · [Raw blocks and stream checks](full-counted-observations.json.gz)
· [Replay hashes](counted-replay.json) · [Compiler recipe](../../window-suffix-monotone/README.md)
