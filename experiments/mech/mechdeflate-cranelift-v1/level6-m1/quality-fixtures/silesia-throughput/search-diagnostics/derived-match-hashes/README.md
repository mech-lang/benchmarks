# Deriving adjacent prefix hashes together

The four-byte hash contains the lower seven bits of the three-byte hash.
Its high byte differs from the three-byte product's high byte by the
fourth input byte times the multiplier's low byte, modulo 256. Both
variants use that relation to derive the original bucket indices from
one full-width hash product. Product keeps the original physical layout.
Shared-base uses the interleaved layout with a single group base.

The model checked the hash identity for 131,071 insertions across three
rebases. Both Cranelift builds reproduced all 81 fixture streams and
destination prefixes and passed independent inflation on all 12 Silesia
files. The corpus output matched libdeflate byte for byte.

The paired timing screen covered dickens, mozilla, nci, webster, and
x-ray with all six actor orders in each traversal. Totals average the
forward and reverse sums of per-file medians.

| Variant | Candidate | Qualified Mech | libdeflate | Candidate / libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: | ---: |
| product | 1.917569 s | 1.878217 s | 1.248927 s | 1.5354× | +2.10% |
| shared-base | 1.978753 s | 1.904084 s | 1.266243 s | 1.5627× | +3.92% |

[Summary and pins](summary.json) · [Raw timings and verification](observations.json.gz)
· [Build inputs](sources.tar.gz) · [Hash model](check-layout.py)
