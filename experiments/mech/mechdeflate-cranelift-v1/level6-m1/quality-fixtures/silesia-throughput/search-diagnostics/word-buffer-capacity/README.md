# Level 6 output appends with the checked capacity

The capacity branch already distinguishes room in the existing backing
from growth. With room, ownership decides whether the writer can append
directly. Growth reaches the existing allocation path. This removes the
duplicate comparison of the requested capacity against the current capacity
on the reuse route.

Each of the eight native append witnesses exercised 600 inputs. The 120
accepted cases per site produced the same bytes and accumulator results
with an unchanged owner count. The remaining cases preserved the canaries.
The linked output passed independent inflation with its destination prefixes.

## Full M1 comparison

The capacity variant took less time than paired Mech in the reverse traversal.
Forward timings were higher for all three workers. The pooled capacity
time was above the previously qualified worker’s absolute time.

| Traversal | Mech | Paired Mech | libdeflate | Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| Forward | 2.137137 s | 2.120994 s | 1.914984 s | 1.1160× |
| Reverse | 2.069520 s | 2.071583 s | 1.875138 s | 1.1037× |
| Pooled | 2.103329 s | 2.096289 s | 1.895061 s | 1.1099× |

The candidate won 81/81 fixtures in each direction. It reproduced 74
libdeflate streams exactly and kept the seven smaller streams. All 12
Silesia outputs matched libdeflate at 67,509,984 bytes.

XML was faster than libdeflate in both directions. Reymont had a paired
score of 0.99992× in reverse and 1.00581× forward.

Each absolute file time averages the two traversal medians. The ratios
come from paired timing blocks within each traversal.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| xml | 28.337 ms | 28.399 ms | 29.134 ms | 0.97322× | 0.97470× |
| reymont | 81.715 ms | 81.840 ms | 81.683 ms | 1.00581× | 0.99992× |
| webster | 420.886 ms | 421.011 ms | 417.090 ms | 1.00684× | 1.01024× |
| dickens | 142.092 ms | 142.083 ms | 140.369 ms | 1.00986× | 1.01262× |
| nci | 159.556 ms | 159.922 ms | 156.264 ms | 1.01726× | 1.02874× |
| samba | 169.703 ms | 169.817 ms | 162.673 ms | 1.04205× | 1.04402× |
| osdb | 86.622 ms | 87.146 ms | 79.678 ms | 1.08843× | 1.09755× |
| sao | 114.927 ms | 115.199 ms | 102.580 ms | 1.12210× | 1.11824× |
| ooffice | 84.181 ms | 84.278 ms | 72.300 ms | 1.16585× | 1.16543× |
| mozilla | 550.552 ms | 551.003 ms | 469.019 ms | 1.27318× | 1.16456× |
| mr | 138.623 ms | 129.111 ms | 105.623 ms | 1.24604× | 1.22143× |
| x-ray | 126.135 ms | 126.480 ms | 78.648 ms | 1.81552× | 1.59653× |

[Fixture and corpus scores](summary.json) · [All timing blocks](observations.json.gz)

The replay reproduced the measured native object and executable byte for byte.

[Native inputs and layout settings](native-inputs.tar.gz) · [Replay](replay.py) ·
[Replay hashes](replay-hashes.json) · [Direct append comparison](../word-buffer-reuse/README.md) ·
[Qualified timing](../match-result-branches/README.md)
