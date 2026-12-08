# Level 6 M1 fifth-byte rejection runs

This census walks the original retry order on six 64 KiB regions in each Silesia file. Queries start in the second half with the prior window prepared. The pinned refill creates the original long gaps. Each query needs five to eight prefix bytes and uses the original bounded first-word retry witness.

The proposed link stores a backward span and a visit count for consecutive records that share a fifth-byte category. A query with a different category can skip those records and charge every skipped visit to the original budget. The modeled entry admits up to 31 records and a span of 1,023 bytes. The census counts only runs with an observed endpoint and saves trailing counts separately.

Across 72 windows, 152,750 queries and 1,141,993 visits, the low two bits cover **59,130 link reads (5.18%)**. Removing the packing limits raises the completed-run estimate to 11.71%. These are counts from the original retry traces. Replaying the packaged inputs reproduced every saved count. Runtime costs remain unmeasured.

| File | Visits | Eligible reads with low two bits | Share | Best sampled category |
| --- | ---: | ---: | ---: | --- |
| dickens | 155,874 | 6,717 | 4.309% | low-2 (4.309%) |
| mozilla | 97,118 | 3,167 | 3.261% | bit-4 (6.743%) |
| mr | 172,273 | 5,737 | 3.330% | low-2 (3.330%) |
| nci | 103,795 | 9,615 | 9.263% | low-2 (9.263%) |
| ooffice | 42,230 | 2,228 | 5.276% | low-4 (6.915%) |
| osdb | 42,645 | 1,104 | 2.589% | low-2 (2.589%) |
| reymont | 184,454 | 14,607 | 7.919% | low-2 (7.919%) |
| samba | 76,689 | 4,402 | 5.740% | low-2 (5.740%) |
| sao | 53,372 | 1,724 | 3.230% | low-2 (3.230%) |
| webster | 96,001 | 4,260 | 4.437% | low-2 (4.437%) |
| x-ray | 6,205 | 6 | 0.097% | bit-4 (0.161%) |
| xml | 111,337 | 5,563 | 4.997% | bit-2 (5.579%) |

Extract the inputs into a scratch directory and run the census from its stage directory. Use an absolute path to the pinned Silesia files and corpus manifest.

```sh
cd fifth-byte-run-skips
python3 -B census.py "$silesia_dir"
```

[Counts by file and window](observations.json.gz) · [Summary](summary.json) · [Replay inputs](inputs.tar.gz) · [Starting qualification](../retained-match-search/README.md)
