# Colocating the three- and four-byte hash heads

The two reference hashes share seven bits. The interleaved layout puts
the corresponding heads in the same group of the existing halfword
row. The shared-word layout puts the three-byte head and two four-byte
heads in a word. It uses one record for both when the fourth byte is
zero. Each mapping preserves the original hash collisions and candidate
order.

The layout model checked all slot identities, 131,071 insertions and
three epoch rebases. Both native builds reproduced the 81 fixture
streams and destination prefixes. All 12 Silesia streams independently
inflated and matched libdeflate at 67,509,984 bytes.

Both traversals timed dickens, mozilla, nci, webster, and x-ray with
all six actor orders. Totals average the forward and reverse sums of
per-file medians.

| Layout | Candidate | Qualified Mech | libdeflate | Candidate / libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: | ---: |
| interleaved | 2.109430 s | 1.877740 s | 1.249133 s | 1.6887× | +12.34% |
| shared-word | 2.244343 s | 1.877277 s | 1.250422 s | 1.7949× | +19.55% |

[Timings and pins](summary.json) · [Raw measurements and stream checks](observations.json.gz)
· [Sources and canonical programs](sources.tar.gz) · [Layout model](check-layout.py)
