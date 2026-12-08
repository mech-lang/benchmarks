# Level 6 checked frequency updates

Four frequency-update routes now reuse the tested owner when it is unique. Their in-place
writes reach the original continuation directly. The original owner-replacement paths
replay from 220 bytes of existing executable padding after the refill kernel.
Three other routes reuse the frequency read from the earlier bounds check. The error
branches retain their targets and original error arguments.

The linked comparison verified the four relocated paths, 129 changed words, and 899
preserved symbol addresses. The saved inputs rebuilt the same object and worker.

## Full M1 comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 2.004206 s | 2.027395 s | 1.873749 s | 81/81 | 4/12 |
| Reverse | 2.002416 s | 2.025358 s | 1.875498 s | 81/81 | 4/12 |
| Pooled | 2.003311 s | 2.026376 s | 1.874623 s | 81/81 in both | 4/12 in both |

The paired comparison saved 23.06 ms. The qualified
time fell 23.43 ms and is 1.06865× libdeflate's time.
The gap to the 1.068877 s target is 0.934434 s.

Dickens, reymont, webster, and xml won both traversals. The 12 Silesia streams matched
libdeflate byte for byte at 67,509,984 bytes. The 81 fixtures include 74 identical and
seven smaller streams. All streams passed independent inflation and destination-prefix checks.

Per-file times average the two traversal medians. Directional ratios use paired timing blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| xml | 27.538 ms | 27.671 ms | 29.195 ms | 0.94692× | 0.94031× |
| reymont | 78.808 ms | 79.405 ms | 81.017 ms | 0.97040× | 0.96712× |
| webster | 405.823 ms | 409.093 ms | 416.320 ms | 0.97491× | 0.97379× |
| dickens | 137.565 ms | 138.616 ms | 141.188 ms | 0.97830× | 0.97311× |
| samba | 163.783 ms | 165.563 ms | 162.449 ms | 1.00859× | 1.01101× |
| nci | 151.962 ms | 153.019 ms | 148.667 ms | 1.01822× | 1.01909× |
| osdb | 82.326 ms | 83.507 ms | 78.153 ms | 1.05431× | 1.05491× |
| sao | 110.504 ms | 112.316 ms | 102.657 ms | 1.07879× | 1.07583× |
| mozilla | 522.512 ms | 529.660 ms | 464.519 ms | 1.12288× | 1.12348× |
| ooffice | 81.048 ms | 82.183 ms | 72.073 ms | 1.12598× | 1.12267× |
| mr | 120.028 ms | 121.477 ms | 99.951 ms | 1.20168× | 1.19960× |
| x-ray | 121.413 ms | 123.865 ms | 78.432 ms | 1.54819× | 1.54726× |

## Six-file screens

Each screen used dickens, nci, reymont, samba, webster, and xml. The differences
sum per-file medians relative to the paired Mech worker.

| Change | Forward difference | Reverse difference |
| --- | ---: | ---: |
| Combine owner reuse and read reuse | -8.356 ms | -7.194 ms |
| Reuse the first frequency read | -2.924 ms | -2.262 ms |
| Reuse the literal counter owner | -2.816 ms | -1.885 ms |
| Reuse the lookahead, length, and distance counter owners | -4.452 ms | -3.956 ms |

[Full scores and times](summary.json) · [Every timing block and stream check](observations.json.gz)

[Exact replay](replay.py) · [Replay inputs](native-inputs.tar.gz) · [Replay hashes](replay-hashes.json) ·
[Relocated route check](outlined-code-check.json) · [Linked text check](replay-link-check.json) ·
[Previous qualified build](../match-search-paths/README.md)
