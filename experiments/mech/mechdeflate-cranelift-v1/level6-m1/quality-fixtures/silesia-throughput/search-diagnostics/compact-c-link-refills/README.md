# Smaller predecessor refills in the C diagnostic

The existing C comparison worker starts with four positions from
the head and reloads four positions per predecessor packet.
These variants keep four positions in each head and store one
or two in the predecessor row. Both retain the exact order and
number of eligible visits across 32 KiB rebases.

Every build reproduced the pinned libdeflate stream on all 81
fixtures and 12 Silesia files. Independent inflation and destination
prefix checks passed. The five-file timing comparison used the
original four-position C worker as its paired control.

| Candidate | Candidate time | Paired C | libdeflate | Candidate / libdeflate | Change vs paired C |
| --- | ---: | ---: | ---: | ---: | ---: |
| refill-one | 1.134072 s | 1.092645 s | 1.249461 s | 0.9076× | +3.79% |
| refill-two | 1.124817 s | 1.092388 s | 1.250310 s | 0.8996× | +2.97% |

[Summary and pins](summary.json) · [Raw timings and verification](observations.json.gz) · [Build inputs](sources.tar.gz)
