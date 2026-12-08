# Level 6 short-input bounds and direct output appends

The short numeric phase reuses two entry bounds for eight guarded reads
of four or eight bytes. Each bound is exclusive and incorporates both the
contiguous-layout check and the available input length. The patched phase
emits 8,412 bytes of ARM64 code, down from 8,600. All 899 symbol addresses
and 1,188,248 other machine-code bytes are identical to the direct-append
worker. The recorded replay reproduced the tested object and executable.

## Full M1 comparison

| Traversal | Mech | Paired Mech | libdeflate |
| --- | ---: | ---: | ---: |
| Forward | 2.141303 s | 2.145865 s | 1.948384 s |
| Reverse | 2.107061 s | 2.108432 s | 1.909452 s |
| Pooled | 2.124182 s | 2.127148 s | 1.928918 s |

The combined worker saved 2.97 ms against paired Mech. The qualified
absolute time remains 2.070723 s. All three actors took longer than in the
qualification run.

Mech won 81/81 fixtures in each direction, including the 8 KiB fixture at
0.92080× forward and 0.94143× reverse. The control also won that fixture in
both directions. The 74 identical and seven smaller fixture streams were
preserved. All 12 Silesia streams matched libdeflate at 67,509,984 bytes
total and passed independent inflation with destination-prefix verification.

XML won in both directions. The table shows XML and the three closest
Silesia losses. Absolute times average the two traversal medians. Each
directional score is the geometric mean of the six paired actor-order
ratios. Pooled scores give the two traversals equal weight.

| File | Mech | libdeflate | Forward | Reverse | Pooled |
| --- | ---: | ---: | ---: | ---: | ---: |
| xml | 28.420 ms | 29.151 ms | 0.97261× | 0.97186× | 0.97223× |
| reymont | 84.411 ms | 84.139 ms | 1.00587× | 1.00137× | 1.00362× |
| webster | 429.038 ms | 424.539 ms | 1.00920× | 1.01185× | 1.01052× |
| dickens | 144.612 ms | 142.943 ms | 1.01140× | 1.01032× | 1.01086× |

[Full scores and medians](summary.json) · [All timing blocks and stream checks](observations.json.gz) ·
[Native inputs](native-inputs.tar.gz) · [Replay](replay.py) ·
[Replay hashes](replay-hashes.json) · [Linked code comparison](replay-link-check.json) ·
[Direct-append base](../vector-match-extension/README.md) ·
[Qualified timing](../match-result-branches/README.md)
