# Page feedback experiment on Apple M1

Across three passes, the [source sampler](source/counts.csv) had 7,216 rejected pages out of 38,191. With [feedback](adaptive/counts.csv) it had 5,065 out of 37,963. Almost all the gain came from nci, where 2,253 fewer pages were rejected. Away from nci the count increased by 102. Missing pins increased by 33,132 overall. The rejection denominator excludes pages the workers never prepared. A missing pin can trigger serial work even when the rejection rate improves.

All 72 outputs matched the published hashes and inflated correctly. This is an untimed diagnostic. The extra observations depend on scheduling. The [plan and source diff](PLAN.md) describe the isolated change. Neither v3 build includes feedback.

The first column for each variant counts a page once if at least one pin disagreed with its sampled or predicted minimum. The next column counts just those rejected pages with no successful pin. The last two columns count pin attempts, including repeated requests for the same page. [Reproduce this table](compare_pages.py) from the two CSV files. Both [source](source/raw.txt) and [experimental](adaptive/raw.txt) transcripts are retained.

| File | Source rejects / prepared | Only rejects | Rejected pins | Missing pins | Feedback rejects / prepared | Only rejects | Rejected pins | Missing pins |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| dickens | 62 / 1,830 (3.4%) | 28 | 4,647 | 22,173 | 85 / 1,835 (4.6%) | 48 | 7,963 | 18,810 |
| mozilla | 1,351 / 9,360 (14.4%) | 447 | 65,376 | 7,425 | 1,349 / 9,347 (14.4%) | 446 | 65,304 | 10,690 |
| mr | 231 / 1,784 (12.9%) | 94 | 10,733 | 18,911 | 232 / 1,792 (12.9%) | 96 | 11,023 | 18,940 |
| nci | 3,201 / 6,123 (52.3%) | 2,547 | 250,860 | 3,772 | 948 / 5,906 (16.1%) | 297 | 39,572 | 41,424 |
| ooffice | 36 / 1,096 (3.3%) | 3 | 1,413 | 12,466 | 36 / 1,103 (3.3%) | 3 | 1,413 | 10,667 |
| osdb | 0 / 1,779 (0.0%) | 0 | 0 | 17,389 | 0 / 1,756 (0.0%) | 0 | 0 | 23,245 |
| reymont | 35 / 1,175 (3.0%) | 12 | 2,215 | 24,450 | 36 / 1,163 (3.1%) | 12 | 2,415 | 23,314 |
| samba | 1,872 / 3,923 (47.7%) | 798 | 125,226 | 7,190 | 1,887 / 3,932 (48.0%) | 811 | 125,925 | 6,505 |
| sao | 0 / 1,273 (0.0%) | 0 | 0 | 19,434 | 0 / 1,293 (0.0%) | 0 | 0 | 14,692 |
| webster | 147 / 7,380 (2.0%) | 86 | 13,189 | 81,657 | 196 / 7,372 (2.7%) | 134 | 18,927 | 78,047 |
| x-ray | 0 / 1,521 (0.0%) | 0 | 0 | 11,834 | 0 / 1,520 (0.0%) | 0 | 0 | 13,646 |
| xml | 281 / 947 (29.7%) | 176 | 19,409 | 8,348 | 296 / 944 (31.4%) | 197 | 21,298 | 8,201 |
| All | 7,216 / 38,191 (18.9%) | 4,191 | 493,068 | 235,049 | 5,065 / 37,963 (13.3%) | 2,044 | 293,840 | 268,181 |
