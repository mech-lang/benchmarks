# Level 6 estimated costs of short match candidates

The C diagnostics compared candidate matches at the same position using
estimated DEFLATE length, distance and literal costs. The alternatives
used the preceding block's code lengths or the fixed code lengths.
The rejection trials also checked whether a short match cost more bits
than the literals it would replace.

The previous-block rejection variant saved **65,816 bytes** over the
four-candidate direct parser. Its streams for mr and x-ray were
smaller than libdeflate's by **12,953** and **402 bytes**, respectively.
The other ten files exceeded the libdeflate sizes. The variant took
**2.307 s**, compared with **1.719 s**
for the paired four-candidate direct parser and **1.875 s**
for pinned libdeflate.

All streams independently decoded to their inputs. The timing run
used six actor orders in each traversal. Corpus time is the average
of the sums of per-file directional medians.

[Per-file timings and sizes](summary.json) ·
[Observations and C source patches](observations.json.gz)
