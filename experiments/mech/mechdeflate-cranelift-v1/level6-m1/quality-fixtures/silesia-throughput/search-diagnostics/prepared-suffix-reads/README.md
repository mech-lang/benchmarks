# Suffix reads in a complete match window

Every probe in the prepared range admits 258 bytes at the query.
A live search starts below a match length of 65 and continues only
below that length. Its four-byte ending therefore fits inside the
prepared window. The main variant uses the full range to remove the
repeated input-length check on the query and ending reads. The second
variant also uses the already-guarded candidate position for a
direct checked predecessor read.

Each worker independently inflated all 93 streams. Both preserved the
81 fixture streams and destination prefixes and produced the same
67,509,984 bytes as libdeflate on the 12 Silesia files.

| Five-file build | Candidate | Paired Mech | libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| Ending | 1.786332 s | 1.798674 s | 1.248963 s | -0.69% |
| Readable | 1.815337 s | 1.799014 s | 1.249469 s | +0.91% |

The totals average the two sums of per-file medians. Each traversal
used all six actor orders. The ending build saved time in both orders.

[Summary](summary.json) · [Raw observations](observations.json.gz) · [Build inputs](sources.tar.gz)

## Full ending comparison

Across both Silesia orders, the candidate took 2.674250 s,
paired Mech took 2.690813 s, and libdeflate took
1.874582 s. All 12 files matched libdeflate byte for byte.
The candidate won 81/81 fixtures forward and 80/81 in reverse.
The reverse time for `heldout-window-32767` was 1.0295×
libdeflate. Its forward time was 0.9603×. The fixture
and every other stream and prefix matched the incumbent.
The prepared-lookahead build remains the qualified reference.

[Full timings](full-ending-summary.json) · [All timing blocks](full-ending-observations.json.gz)
