# Level 6 M1 packed-history encoder

The packed long-match index stores two ordered distances per long entry. The rows use 640 KiB together. The flat Mech rows pack pairs of short entries into each word.
The compiler accepted the nested record in the canonical program, then declined to emit native code because structural child expansion had no native witness.

The scalar variant uses the same packed layout with the original search. The word variant visits two candidates from each long entry. The grouped variant also combines short-link writes where two complete halfwords share a word.
All four workers reproduced the 12 libdeflate streams and all 81 qualified fixture streams. The fixtures retained 74 identical and seven smaller outputs. Independent inflation and destination-prefix checks passed.

## Paired screens

Each run timed five files in both traversal orders with all six actor orders. The summed times average the per-file forward and reverse medians. Mr comes from the same paired run on each row.

| Candidate | Paired control | Candidate (ms) | Control (ms) | Mr candidate (ms) | Mr control (ms) | Mr libdeflate (ms) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| packed-word | qualified | 2254.143 | 1125.130 | 224.455 | 107.060 | 100.523 |
| packed-word | source-control | 2248.249 | 1656.075 | 222.424 | 159.327 | 99.851 |
| packed-word | packed-scalar | 2242.640 | 2173.706 | 227.855 | 211.766 | 101.169 |
| packed-group | packed-word | 2259.549 | 2211.652 | 226.763 | 222.606 | 100.022 |

The packed word search took longer on Mr even with the same packed layout. The grouped writes increased elapsed time on all five measured files. The screen supports using the qualified worker as the next control.

[All paired timings and build identities](summary.json) · [Raw timing blocks and stream checks](observations.json.gz) · [Source, canonical programs, settings, and replay](native-inputs.tar.gz)

All four canonical programs reproduced their timed objects and workers byte for byte. [Replayed hashes](replay-hashes.json)

## Two links in an existing halfword

The census replayed the earlier five-through-eight-byte suffix probes across six windows per file. Each percentage counts the available nonoverlapping pairs whose two gaps fit the indicated fields. A tagged halfword can hold two layouts, each using 14 bits for the distances.

| File | Probes | Possible pairs | 7 + 7 bits | 7 + 7 or 9 + 5 bits | 7 + 7 or 5 + 9 bits |
| --- | ---: | ---: | ---: | ---: | ---: |
| mr | 17,260 | 81,794 | 14.37% | 17.94% | 18.26% |
| x-ray | 2,445 | 2,330 | 0.94% | 1.24% | 1.20% |
| mozilla | 8,352 | 46,476 | 57.90% | 60.77% | 60.47% |
| webster | 15,291 | 43,376 | 17.37% | 20.80% | 20.73% |

[Census and input pins](local-pair-census.json) · [Census driver](local-pair-census.py)

[Isolated refill and search results](../paired-history-refill/README.md) · [Qualified comparison](../retained-match-search/README.md)
