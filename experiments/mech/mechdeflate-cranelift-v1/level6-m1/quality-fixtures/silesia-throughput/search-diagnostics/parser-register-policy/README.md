# Register allocation and word pairing in the separate parser

The instruction profile attributed 88.57% of the weighted samples
to this parser. Several of its busiest instructions load from the
frame. The default-registers trial uses the ordinary register
preference and reduces the parser frame from 3,280 to 2,976 bytes.
The paired-region-words trial enables adjacent word pairing in
checked helper functions and retains the 3,280-byte frame. Both
use the qualified Mech source, canonical program, compiler and
parser boundaries. [Instruction profile](../outlined-parser-profile/README.md)

Both native builds independently inflated all 81 fixture streams
and 12 Silesia streams, reproducing the qualified raw streams and
destination prefixes. The five-file timing screen used all six
actor orders in each traversal.

| Build | Mech | Paired Mech | libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| Default registers | 1.900171 s | 1.895671 s | 1.361353 s | +0.24% |
| Paired helper words | 1.993400 s | 1.994083 s | 1.412844 s | −0.03% |

The register-preference result ranged from 0.82% slower forward to
0.35% faster in reverse. The word-pair result ranged from 1.13%
slower forward to 1.27% faster in reverse. The libdeflate control
ranged from 1.352 to 1.457 seconds across traversals. Neither timing
screen established a consistent gain.

[Timing summary and pins](summary.json) · [Raw observations and stream checks](observations.json.gz)
· [Build inputs](sources.tar.gz) · [Qualified build](../scan-region-layout/README.md)
