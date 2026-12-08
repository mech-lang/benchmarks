# Paired predecessor scans on M1

The Cranelift prepared scan reads two ordered predecessor gaps together. Both candidates retain their original visit numbers. It recomputes the suffix test when a candidate extends the match. The suffix-bound variant can also skip both candidates when the prepared suffix index proves that both distances are too short.

All three scan layouts reproduced the reference's frontier, pending lookahead, match tokens, and frequency updates. The isolated comparison covered 4,916,665 sampled bytes. The packed pair used 4.02% less time. Adding the suffix-bound calculation changed the time by +5.05%.

## Refill and scan in the same timed interval

The two-link layout increases the long head and link widths to 32 bits, while the short rows stay 16-bit. The alternate layout keeps the original allocation and places each second link in the inactive 16 KiB ring segment. Every admitted fill preserves the preceding 32 KiB and the current 16 KiB for the ordinary long links. Candidates in older segments use the ordinary walk. The sample checks retained long rows, short rows, and both packed successors against the sequential model, including wraparound and dense collisions.

Each timed range charges one 16 KiB refill and the following prepared scan. It uses all six actor orders, with the previous history state restored outside timing. Epoch rebasing and Huffman output are outside these intervals. The last two columns use within-block ratios. The middle columns report absolute medians in microseconds.

| File | Isolated paired scan change | Scalar µs | Paired µs | Inactive segment µs | Paired change | Inactive segment change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dickens | -3.05% | 185.96 | 179.46 | 211.15 | -2.51% | +13.37% |
| mozilla | -6.99% | 106.96 | 107.00 | 113.85 | +0.29% | +9.55% |
| mr | -14.49% | 192.12 | 171.85 | 209.88 | -8.46% | +10.89% |
| nci | -8.34% | 57.58 | 53.54 | 66.85 | -7.27% | +16.80% |
| ooffice | -1.37% | 139.65 | 142.29 | 155.67 | +1.98% | +12.19% |
| osdb | +2.40% | 84.67 | 87.56 | 99.10 | +2.71% | +17.48% |
| reymont | -11.16% | 169.92 | 151.98 | 183.17 | -9.80% | +7.98% |
| samba | -6.09% | 89.58 | 88.29 | 100.56 | -0.68% | +13.64% |
| sao | -1.50% | 171.37 | 174.77 | 191.25 | +2.34% | +12.14% |
| webster | -3.93% | 136.48 | 131.42 | 153.88 | -3.62% | +12.28% |
| x-ray | +4.84% | 132.71 | 142.44 | 149.35 | +8.34% | +14.23% |
| xml | -9.72% | 34.96 | 35.23 | 43.79 | -0.70% | +22.49% |

Including refill, the pooled paired changes were -0.39% for pairs and +13.29% for the inactive-segment layout.

## Refill-only code shapes

The direct-store and vector-store builds use the same paired representation, with a single-table shuffle for the four sliding hash inputs. The byte model checked 294,908 synthetic positions across epoch rebases. The generated refills also reproduced every prepared sample's heads and links.

| File | Existing paired µs | Direct µs | Vector µs | Direct change | Vector change |
| --- | ---: | ---: | ---: | ---: | ---: |
| dickens | 20.00 | 21.54 | 23.46 | +7.66% | +17.19% |
| mozilla | 21.52 | 22.92 | 24.69 | +6.34% | +15.32% |
| mr | 26.31 | 26.90 | 28.08 | +2.70% | +6.93% |
| nci | 17.12 | 18.88 | 20.29 | +10.03% | +18.39% |
| ooffice | 21.38 | 22.77 | 24.83 | +6.52% | +16.08% |
| osdb | 22.46 | 23.71 | 25.92 | +5.60% | +15.40% |
| reymont | 17.79 | 19.54 | 21.21 | +9.78% | +19.08% |
| samba | 23.88 | 24.85 | 26.08 | +4.88% | +12.52% |
| sao | 22.83 | 24.10 | 26.33 | +5.59% | +15.22% |
| webster | 19.04 | 20.62 | 22.46 | +8.12% | +17.76% |
| x-ray | 23.71 | 24.96 | 27.21 | +5.24% | +14.89% |
| xml | 16.58 | 18.21 | 19.79 | +9.70% | +19.12% |

## Complete Mech source build

The full paired source changes the history rows to 32-bit elements and uses the paired suffix walk in the full sliding window. It and the source control use the same compiler and unweighted settings.

The candidate took **4.045878 s**, the paired source control **2.798616 s**, and libdeflate **1.978346 s**. It won 81/81 fixtures forward and 81/81 in reverse. The Silesia counts were 0/12 and 0/12. Every input passed independent inflation and destination-prefix checks. All 12 Silesia streams matched libdeflate. The fixture outputs include 74 identical and seven smaller streams.

Replaying the saved canonical program and compiler settings reproduced the measured object and executable byte for byte. The summary records the driver, inputs, and output digests. [Full-source rebuild inputs](source-inputs.tar.gz)


The starting qualified Silesia time is **1.771395 s**. The target is 1.068877 s.

[Raw measurements and witnesses](observations.json.gz) · [Summary and hashes](summary.json) · [Native replay script](replay.py) · [Native replay inputs](native-inputs.tar.gz) · [Replay hashes](replay-hashes.json) · [Starting qualification](../retained-match-search/README.md)

Rebuild the checked source artifact from the saved canonical program. Set the paths to the same Mech compiler driver and fixture link inputs.

```sh
mkdir "$mech_rebuild"
tar -xzf source-inputs.tar.gz -C "$mech_rebuild"
python3 -B "$mech_rebuild/emit.py" "$mech_rebuild" "$mech_rebuild/native" --driver "$mech_driver"
/usr/bin/clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip "$fixture_host" "$fixture_runtime" "$mech_rebuild/native/program.o" "$fixture_allocator" -o "$mech_rebuild/worker"
```
