# Level 6 direct match-search exits

The selected AArch64 build sends incoming search exits directly to the consuming blocks.
On the initial search's final budget check, the exhausted edge also goes directly to the
consumer. The retry edge preserves the original retry conditions and state.
The replay rebuilt the same object and executable. Its comparison found nine changed
instruction words and preserved all 899 linked symbol addresses.

The sampler used the qualified packed-history build and verified its parser, refill kernel,
and compressed streams. Match search accounted for 38.8% of the samples on nci and 32.0%
on samba. The samples informed which sites to test. [Sampler inputs and results](profile-inputs.tar.gz)

## Full M1 comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 2.026178 s | 2.031090 s | 1.875754 s | 81/81 | 4/12 |
| Reverse | 2.027302 s | 2.030794 s | 1.874590 s | 81/81 | 4/12 |
| Pooled | 2.026740 s | 2.030942 s | 1.875172 s | 81/81 in both | 4/12 in both |

The paired run saved 4.20 ms.
The result came in 3.46 ms below the
previous qualified time at 1.08083× libdeflate.
The remaining gap to 1.068877 s is 0.957863 s.

Dickens, reymont, webster, and xml won in both directions. The 12 corpus outputs matched
libdeflate byte for byte at 67,509,984 bytes. The fixtures retained 74 identical streams and
seven smaller streams. All 93 compressed streams and their destination prefixes passed
independent verification.

The per-file times average the two traversal medians. Directional ratios use paired timing blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| xml | 27.675 ms | 27.826 ms | 29.287 ms | 0.94341× | 0.94704× |
| reymont | 79.476 ms | 79.494 ms | 81.062 ms | 0.97822× | 0.97932× |
| webster | 408.856 ms | 410.277 ms | 416.949 ms | 0.97929× | 0.98175× |
| dickens | 138.593 ms | 138.979 ms | 140.397 ms | 0.98664× | 0.98706× |
| samba | 165.471 ms | 165.887 ms | 162.377 ms | 1.02432× | 1.01844× |
| nci | 153.140 ms | 153.055 ms | 148.632 ms | 1.03660× | 1.02690× |
| osdb | 83.557 ms | 83.922 ms | 78.126 ms | 1.06881× | 1.07094× |
| sao | 112.510 ms | 112.881 ms | 103.035 ms | 1.09034× | 1.09284× |
| mozilla | 529.793 ms | 530.545 ms | 464.857 ms | 1.13954× | 1.13929× |
| ooffice | 82.137 ms | 82.245 ms | 72.020 ms | 1.14715× | 1.13967× |
| mr | 121.553 ms | 121.816 ms | 99.834 ms | 1.21810× | 1.21761× |
| x-ray | 123.978 ms | 124.014 ms | 78.596 ms | 1.57938× | 1.57538× |

## Six-file screens

Each variant reproduced all 93 streams. The screens covered dickens, nci, reymont, samba,
webster, and xml. Differences sum the per-file median changes versus paired Mech.

| Change | Forward difference | Reverse difference |
| --- | ---: | ---: |
| Direct exits, paired loads, and shorter checks | +3.242 ms | -3.229 ms |
| Shorter admission and selection checks | -6.352 ms | -0.984 ms |
| Constant propagation follow-up | -1.149 ms | -0.258 ms |
| Immediate values for constant spill slots | -0.225 ms | +0.800 ms |
| Direct match exits | -2.733 ms | -3.348 ms |
| Paired loads and mismatch offsets | -2.090 ms | -0.821 ms |
| Parallel prefix and suffix reads | +7.289 ms | +6.459 ms |

Direct exits improved both closest files in both screen directions. The combined rewrite
regressed nci in its forward screen. The constant-propagation follow-up folded zero extra
branches and emitted the same worker as the immediate-value trial. The duplicate timing
is recorded with the screen observations. [Duplicate record](duplicate-screen.json)

[Full scores and timings](summary.json) · [Every timing block and stream check](observations.json.gz)

[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) ·
[Replayed hashes](replay-hashes.json) · [Linked text check](replay-link-check.json) ·
[Previous qualified build](../refill-gap-stores/README.md)
