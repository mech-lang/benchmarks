# Prediction feedback on Apple M1

Across three passes over all 12 files, the [program sample](source/counts.csv) rejected 7,250 of 38,588 prepared pages (18.8%). [Feedback](adaptive/counts.csv) rejected 5,081 of 38,518 (13.2%). On nci the count fell by 2,213. On the remaining files combined it rose by 44. Missing pin requests increased by 12,532 across the panel. A missing pin may require serial work.

Both arms verified all 36 output identities and inflated the streams. The two Level 6 objects differed in one byte, the policy flag. Their [instruction bytes](code.txt) matched. This [untimed diagnostic](PLAN.md) includes scheduling effects. The [timing protocol](../proof-12/PLAN.md) uses separate executables without counters.

Each page enters the first count once if any live floor disagrees. Only rejects counts those rejected pages that never had a successful pin. The last two columns of each arm count requests, including retries. Missing requests have no prepared page to include in the denominator. [Reproduce this table](compare_pages.py) from the two ledgers. Raw [sample](source/raw.txt) and [feedback](adaptive/raw.txt) observations are retained.

| File | Source rejects / prepared | Only rejects | Rejected pins | Missing pins | Feedback rejects / prepared | Only rejects | Rejected pins | Missing pins |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| dickens | 65 / 1,847 (3.5%) | 28 | 4,923 | 15,357 | 84 / 1,843 (4.6%) | 46 | 7,753 | 11,567 |
| mozilla | 1,354 / 9,369 (14.5%) | 446 | 65,503 | 3,105 | 1,356 / 9,370 (14.5%) | 450 | 65,857 | 2,288 |
| mr | 249 / 1,811 (13.7%) | 103 | 11,882 | 8,210 | 247 / 1,812 (13.6%) | 102 | 12,068 | 8,152 |
| nci | 3,204 / 6,126 (52.3%) | 2,551 | 251,167 | 3,102 | 991 / 6,060 (16.4%) | 315 | 40,933 | 15,810 |
| ooffice | 36 / 1,119 (3.2%) | 3 | 1,413 | 4,099 | 36 / 1,119 (3.2%) | 3 | 1,413 | 4,495 |
| osdb | 0 / 1,831 (0.0%) | 0 | 0 | 6,320 | 0 / 1,816 (0.0%) | 0 | 0 | 10,751 |
| reymont | 35 / 1,192 (2.9%) | 12 | 2,425 | 17,113 | 36 / 1,190 (3.0%) | 12 | 2,496 | 18,064 |
| samba | 1,867 / 3,925 (47.6%) | 793 | 124,488 | 6,368 | 1,886 / 3,946 (47.8%) | 811 | 126,112 | 2,430 |
| sao | 0 / 1,300 (0.0%) | 0 | 0 | 14,705 | 0 / 1,315 (0.0%) | 0 | 0 | 9,983 |
| webster | 156 / 7,559 (2.1%) | 90 | 13,944 | 13,166 | 164 / 7,554 (2.2%) | 98 | 14,936 | 19,524 |
| x-ray | 0 / 1,541 (0.0%) | 0 | 0 | 4,059 | 0 / 1,540 (0.0%) | 0 | 0 | 3,526 |
| xml | 284 / 968 (29.3%) | 175 | 19,639 | 3,405 | 281 / 953 (29.5%) | 174 | 19,435 | 4,951 |
| All | 7,250 / 38,588 (18.8%) | 4,201 | 495,384 | 99,009 | 5,081 / 38,518 (13.2%) | 2,011 | 291,003 | 111,541 |
