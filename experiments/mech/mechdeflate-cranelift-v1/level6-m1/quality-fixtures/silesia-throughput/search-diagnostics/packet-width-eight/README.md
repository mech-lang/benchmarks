# Eight-position heads in the C diagnostic

The existing C comparison worker starts with four positions from
the head and reloads four positions per predecessor packet.
Both variants keep eight positions in each head. The first
stores four in each predecessor row and the second stores
eight. Both retain the exact order and number of eligible
visits across 32 KiB rebases.

Every build reproduced the pinned libdeflate stream on all 81
fixtures and 12 Silesia files. Independent inflation and destination
prefix checks passed. The five-file timing comparison used the
original four-position C worker as its paired control.

| Candidate | Candidate time | Paired C | libdeflate | Candidate / libdeflate | Change vs paired C |
| --- | ---: | ---: | ---: | ---: | ---: |
| head-eight | 1.270652 s | 1.154992 s | 1.320504 s | 0.9622× | +10.01% |
| full-eight | 1.274411 s | 1.130576 s | 1.296863 s | 0.9827× | +12.72% |

[Summary and pins](summary.json) · [Raw timings and verification](observations.json.gz) · [Build inputs](sources.tar.gz)
