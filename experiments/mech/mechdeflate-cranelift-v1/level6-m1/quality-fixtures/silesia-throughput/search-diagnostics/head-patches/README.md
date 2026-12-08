# Sparse history refills and literal runs on M1

The best parallel level 6 run took **1.311881 s** across Silesia against **1.877013 s** for matched libdeflate. Mech used **0.69892×** libdeflate’s total time. It won all 81 fixtures and 11 of 12 Silesia files in both orders. The gap to 1.068877 s is **0.243004 s**.

All four builds reproduced the frozen Mech outputs. Seven fixtures remained smaller than libdeflate’s and 74 were identical. All 12 Silesia streams matched libdeflate byte for byte at 67,509,984 compressed bytes in total.

| Build | Mech | Paired frozen Mech | libdeflate | Fixture wins in both orders | Silesia wins in both orders |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sparse head updates | 1.378389 s | 1.773370 s | 1.877262 s | 81/81 | 11/12 |
| Earlier lookup of prepared matches | 1.396526 s | 1.771985 s | 1.874979 s | 81/81 | 11/12 |
| Batched literal tally | 1.341166 s | 1.809115 s | 1.916655 s | 81/81 | 11/12 |
| Prepared literal run lengths | **1.311881 s** | 1.774576 s | 1.877013 s | **81/81** | 11/12 |

## Per-file times with prepared literal run lengths

Times average the two traversal medians. Ratios are geometric means of the paired timing blocks. The forward and reverse corpus totals were 1.312151 s and 1.311611 s respectively.

| File | Mech (ms) | libdeflate (ms) | Paired ratio |
| --- | ---: | ---: | ---: |
| dickens | 80.689 | 141.002 | 0.56941× |
| mozilla | 376.754 | 464.778 | 0.80820× |
| mr | 76.030 | 100.091 | 0.75876× |
| nci | 83.299 | 148.975 | 0.55782× |
| ooffice | 63.124 | 72.159 | 0.86152× |
| osdb | 50.541 | 78.286 | 0.64565× |
| reymont | 41.091 | 81.101 | 0.50736× |
| samba | 100.288 | 162.990 | 0.61344× |
| sao | 67.106 | 103.008 | 0.65090× |
| webster | 253.820 | 417.002 | 0.60861× |
| x-ray | 102.391 | 78.439 | 1.30589× |
| xml | 16.748 | 29.182 | 0.57403× |

## How the writes were reduced

In a complete refill, the head ordinal identifies the entries written by the current page. The producer supplies only groups of four entries with a new ordinal, or supplies the full table when more than half of those groups have changed. A counted run with sparse head updates wrote 954,426,936 head-table bytes across 12,703 imported pages. Full head copies across those same pages would write 2,497,511,424 bytes.

The earlier lookup leaves the original match rules in control of the prepared outcomes. A cached literal run uses the ordinary frequency table and stops at the existing scan limit or the end of the page. The producer records the length of consecutive compatible misses in their unused distance fields. The counted span run processed 14,733,633 literal bytes using these lengths. The measured Mozilla process peaked at 91.5 MiB.

A separate counted pass matched the producer’s estimated minimum length on 16,282,822 of 17,483,283 positive primary lookups, or 93.13%. The counts are available per input and per minimum length. [Raw measurements, stream checks, and floor counts](observations.json.gz) · [Numeric summary](summary.json)

## Rebuild

The rebuilt span worker reproduced the timed executable, the patched native object, and both host libraries byte for byte. All 93 replayed streams passed independent inflation and prefix checks. Seven additional inputs exercised the size cutoff and table boundaries under three producer counts.

```sh
python3 -B replay.py "$mech_replay_output" \
  --variant spans \
  --base-artifact "$mech_frozen_parser_build" \
  --fixture-runtime "$mech_fixture_runtime" \
  --allocator "$mech_allocator"
```

[Previous prepared-history measurements](../streamed-probes/README.md) · [Frozen parser input](../retained-match-search/README.md) · [Rebuild sources](rebuild-inputs.tar.gz) · [Replayed build](replay-verified-build.json) · [Replayed stream checks](replay-verified-streams.json)
