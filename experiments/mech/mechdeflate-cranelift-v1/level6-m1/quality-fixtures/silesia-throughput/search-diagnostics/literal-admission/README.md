# Level 6 literal admission

The control-flow trace checked 77,533 states. At every normal entry to the
literal decision, the scan flag is set and the position is below the checked stop.
The sole disabled entry reaches the original match continuation through a two-instruction
stub. The literal path uses those facts to remove the flag reload and the increment-overflow
check. The selected build also removes the dead flag store and reuses the original prefix
index with a scaled halfword load.

The package replayed the exact object and executable. The linked branch check verified
ten destinations and preserved the previous 220 bytes of outlined counter code.
The profile reproduced the current parser, refill, outlined code, and compressed outputs.
[Linked branches](linked-branches.json) · [Profile inputs and samples](profile-inputs.tar.gz)

## Full M1 comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 1.985757 s | 2.003927 s | 1.874887 s | 81/81 | 5/12 |
| Reverse | 1.988392 s | 2.005078 s | 1.877073 s | 81/81 | 5/12 |
| Pooled | 1.987075 s | 2.004503 s | 1.875980 s | 81/81 in both | 5/12 in both |

Samba became the fifth win, at 0.193% less time forward and
0.031% less in reverse. Nci is the closest remaining loss at
1.457% pooled.

The paired comparison saved 17.43 ms. The new
qualified time fell 16.24 ms and is
1.05922× libdeflate's time.
The gap to the 1.068877 s target is 0.918198 s.

Dickens, reymont, samba, webster, and xml won both traversals. Silesia streams matched
libdeflate byte for byte at 67,509,984 bytes. The fixtures retained 74 identical and
seven smaller streams. All 93 streams passed independent inflation and prefix checks.

Per-file times average the two traversal medians. Directional ratios use paired timing blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| xml | 27.324 ms | 27.519 ms | 29.205 ms | 0.93306× | 0.93715× |
| reymont | 78.575 ms | 78.934 ms | 81.346 ms | 0.96357× | 0.96908× |
| webster | 403.195 ms | 406.097 ms | 416.566 ms | 0.96784× | 0.96886× |
| dickens | 136.823 ms | 137.809 ms | 140.722 ms | 0.97090× | 0.97274× |
| samba | 162.435 ms | 163.985 ms | 162.575 ms | 0.99807× | 0.99969× |
| nci | 151.041 ms | 151.741 ms | 148.811 ms | 1.01542× | 1.01372× |
| osdb | 81.311 ms | 82.427 ms | 78.206 ms | 1.04048× | 1.04003× |
| sao | 108.581 ms | 110.680 ms | 102.693 ms | 1.05607× | 1.05698× |
| mozilla | 517.175 ms | 522.487 ms | 464.740 ms | 1.11271× | 1.11152× |
| ooffice | 80.414 ms | 81.071 ms | 72.091 ms | 1.11564× | 1.11663× |
| mr | 119.250 ms | 120.054 ms | 99.819 ms | 1.19454× | 1.19495× |
| x-ray | 120.951 ms | 121.697 ms | 79.207 ms | 1.52961× | 1.52217× |

## Six-file screens

Each screen used dickens, nci, reymont, samba, webster, and xml.
The differences sum per-file medians relative to the paired Mech worker.

| Change | Forward difference | Reverse difference |
| --- | ---: | ---: |
| Specialized admission with direct branches and the dead flag store removed | -6.462 ms | -8.001 ms |
| Specialized admission with conditional comparisons | -4.299 ms | -5.073 ms |
| Specialized admission with the dead flag store removed | -4.085 ms | -5.088 ms |

[Full scores and times](summary.json) · [Every timing block and stream check](observations.json.gz)

[Exact replay](replay.py) · [Replay inputs](native-inputs.tar.gz) · [Replay hashes](replay-hashes.json) ·
[Linked text check](replay-link-check.json) · [Previous qualified build](../tally-ownership/README.md)
