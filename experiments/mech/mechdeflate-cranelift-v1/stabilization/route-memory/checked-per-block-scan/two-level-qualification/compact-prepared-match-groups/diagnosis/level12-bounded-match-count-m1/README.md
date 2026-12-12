# Cached match-length checks on M1

The baseline is the published C11 archive with SHA-256 `af328169fa9ede9fa22b7942eedf2c8db297627606254c6eb2c871c417b87c85`.
The focused diagnostic link replaces its Level 12 object. Each comparison records one timed call per actor and file with exact byte counts, reference hashes and independent inflation.

| Candidate | Silesia file | Mech (ms) | libdeflate (ms) | Mech / libdeflate |
| --- | --- | ---: | ---: | ---: |
| Bound the match count in the encoder | mr | 2281.260 | 2269.219 | 1.00531× |
| Bound the match count in the encoder | sao | 370.838 | 385.200 | 0.96272× |
| Bound the match count in the encoder | x-ray | 352.449 | 345.366 | 1.02051× |
| Bound the match count in the encoder | xml | 998.362 | 1224.186 | 0.81553× |

The first bounded-count build lost the selected cost-table read proof after control-flow cleanup. The widened comparison now preserves the guard on the current ordinal and its offset.
The measured bounded-count object kept all four frozen streams and lost on x-ray and mr.

[Raw measurements](timings.csv) · [Earlier selected-read refusal](initial-read-refusal.txt) · [Object and profile hashes](identities.json)
