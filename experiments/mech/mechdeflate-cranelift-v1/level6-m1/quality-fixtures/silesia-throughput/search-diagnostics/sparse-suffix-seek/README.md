# Exact suffix seeks using existing history

The C diagnostics consider a complete sparse suffix bucket. They skip
packed prefix positions in groups when locating an eligible candidate
and deduct each skipped visit from the existing budget. Both searches
use the control's packed predecessor records.

The Mech sole-suffix variants confirm that the suffix has only one
live candidate, check its bytes and seek it through the remaining
prefix links. The matching-heads variant can check a shared first
candidate before loading the next link.

The C diagnostics reproduced all 81 libdeflate fixture streams.
The Mech builds preserved all 81 qualified streams and destination
prefixes, including the seven smaller streams. Every build independently
inflated all 12 Silesia files and matched libdeflate byte for byte.

The screen covered dickens, mozilla, nci, webster, and x-ray with all
six actor orders in both traversals. The C rows pair with the
four-predecessor comparator. Mech pairs with the qualified worker.

| Candidate | Candidate time | Paired control | libdeflate | Candidate / libdeflate | Change vs control |
| --- | ---: | ---: | ---: | ---: | ---: |
| seek | 1.167465 s | 1.095068 s | 1.252696 s | 0.9320× | +6.61% |
| seek-deep | 1.336533 s | 1.241302 s | 1.424913 s | 0.9380× | +7.67% |
| sole-seek | 2.437560 s | 2.393606 s | 1.564338 s | 1.5582× | +1.84% |
| far-seek | 2.323536 s | 2.209077 s | 1.447610 s | 1.6051× | +5.18% |
| matching-heads | 1.925318 s | 1.897053 s | 1.251979 s | 1.5378× | +1.49% |

[Summary and pins](summary.json) · [Raw timings and verification](observations.json.gz)
· [Build inputs](sources.tar.gz) · [Mech builder](build-mech.py) · [C builder](build-c.py)
