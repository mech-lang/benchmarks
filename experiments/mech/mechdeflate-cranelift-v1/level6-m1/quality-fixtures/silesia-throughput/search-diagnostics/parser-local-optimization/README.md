# Additional cleanup inside the separate parser

The alternate compiler reproduced the qualified parser object
byte for byte with the same settings. The first variant ran
local control-flow cleanup in the parser. The second additionally
replaced guarded defaulted reads with single reads through a
selected safe address. The compiler folded 70 of those reads
inside the parser and 429 in the entry function.

Both variants preserved the 81 fixture streams and destination
prefixes. All 12 Silesia files matched libdeflate byte for byte
after independent inflation.

| Five-file build | Candidate | Paired Mech | libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| local-cleanup | 1.884804 s | 1.866807 s | 1.349268 s | +0.96% |
| defaulted-loads | 2.006659 s | 1.993591 s | 1.429054 s | +0.66% |

The paired libdeflate totals ranged from 1.291 to 1.487 s
between traversals, compared with about 1.249 s in the earlier
screen. Each traversal retained all six actor orders. The
separately compiled parser remains the qualified reference.

[Timing summary](summary.json) · [Observations](observations.json.gz) · [Build inputs](sources.tar.gz)
