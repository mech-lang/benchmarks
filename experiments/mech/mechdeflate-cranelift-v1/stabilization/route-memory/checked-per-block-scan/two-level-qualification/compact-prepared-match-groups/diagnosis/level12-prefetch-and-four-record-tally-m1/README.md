# Level 12 prefetch and mixed tally on M1

Both checked candidates use the rebased scalar literal tally and earlier dense matcher prefetch. The eight-record candidate also groups two vector chunks in the mixed tally. The four-record candidate uses the original group width in that path. Every x-ray output matched the frozen stream and inflated independently.

The eight-record comparison used the published release as its baseline. The four-record comparison used the verified eight-record diagnostic object as its baseline. Both comparisons used the same C11 boundary, pinned libdeflate, warmups and balanced actor slots.

| Candidate | First actor | Prior Mech ms | Prior libdeflate ms | Candidate Mech ms | Candidate libdeflate ms | Candidate Mech / libdeflate |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Eight records | mech | 348.967 | 345.022 | 343.113 | 345.004 | 0.994518× |
| Eight records | libdeflate | 349.780 | 345.240 | 343.649 | 345.255 | 0.995349× |
| Four records | mech | 343.985 | 344.700 | 342.875 | 345.052 | 0.993690× |
| Four records | libdeflate | 343.375 | 344.997 | 343.458 | 345.238 | 0.994847× |

Both candidates won x-ray in both orders. The eight-record candidate lost distribution-change in its first focused fixture comparison. The four-record candidate won all three focused fixtures in both orders. The four-record reverse x-ray time was 0.083 ms higher than its eight-record baseline. These measurements cover the focused cases.

[Eight-record x-ray rows](eight-paired-x-ray.json) · [Four-record x-ray rows](four-paired-x-ray.json) · [Eight-record fixtures](eight-fixtures-summary.json.gz) · [Four-record fixtures](four-fixtures-summary.json.gz) · [Object hashes](identities.json)
