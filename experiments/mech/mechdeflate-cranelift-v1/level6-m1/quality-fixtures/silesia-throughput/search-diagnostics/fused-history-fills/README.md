# Separate tail loop for Level 6 history preparation

The grouped update trial writes four source positions through
one pair of mutable history rows. Both variants with a separate
tail loop process complete four-position groups first and use
the existing single-position update for the final few entries.
The tail-only build retains the original update for full groups.

Every build reproduced the qualified 81 fixture streams and
destination prefixes, including the seven smaller streams.
All 12 Silesia outputs independently inflated and matched
libdeflate byte for byte at 67,509,984 bytes.

Each screen used dickens, mozilla, nci, webster, and x-ray with
all six actor orders per traversal. The paired Mech worker used
unweighted register allocation and compiled the parser in the entry
function.

| Build | Mech | Paired Mech | libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| Grouped update | 1.781413 s | 1.769679 s | 1.249292 s | +0.66% |
| Grouped update and separate tail | 1.764889 s | 1.769713 s | 1.248613 s | −0.27% |
| Separate tail only | 1.736772 s | 1.769627 s | 1.249105 s | −1.86% |

The tail-only change took 1.88% less time forward and 1.83% less
time in reverse. It was selected for the full test with the
separately compiled parser.

[Screen timings](summary.json) · [Raw timings and stream checks](observations.json.gz)
· [Sources and canonical build inputs](sources.tar.gz)

## Full comparison with the complete parser outlined

The separate tail build won 81/81 fixtures in both orders.
It preserved the qualified fixture streams and destination prefixes.
All 12 Silesia streams matched libdeflate at 67,509,984 bytes
after independent inflation.

Silesia took 2.605187 s for the candidate, 2.597141 s for paired Mech
and 1.874780 s for libdeflate. The candidate took 0.31% longer
than paired Mech. It won 0/12 Silesia files in either order.

The package reproduced the native object and executable byte for
byte. The parser body was 115,328 bytes with a 3,296-byte frame.

[Full timings and hashes](full-outlined-summary.json) · [Every timing block and stream check](full-outlined-observations.json.gz)
· [Build package](outlined-inputs.tar.gz) · [Replay command](replay-package.sh) · [Replay hashes](replay-hashes.json)

## Direct match-scan comparison

The separate tail loop in the entry function and the version with
only its match scan outlined both reproduced all 93 verified streams
and destination prefixes. The five-file screen used the current
qualified worker as the paired Mech control and all six actor orders
in both traversals.

| Build | Candidate | Qualified Mech | Pinned libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| Separate tail in the entry | 1.736814 s | 1.736399 s | 1.249307 s | +0.02% |
| Separate tail with outlined match scan | 1.771847 s | 1.736645 s | 1.249262 s | +2.03% |

The entry candidate saved 0.156 ms in reverse and used 0.986 ms more
forward. The outlined match scan took about 35 ms more in each
traversal. The complete-parser build at 2.598124 s remains qualified.

[Direct timings](direct-scan-summary.json) · [All observations](direct-scan-observations.json.gz)
· [Outlined scan build inputs](scan-inputs.tar.gz) · [Entry build inputs](sources.tar.gz)
